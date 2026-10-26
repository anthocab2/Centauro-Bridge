import copy
import csv
import io
import json
from dataclasses import replace

import mongomock
import pytest

from centauro_atlas_bridge.application.models import InputError, Request
from centauro_atlas_bridge.dashboard import inspector
from centauro_atlas_bridge.dashboard.library import (
    Notebook,
    catalog,
    comparison,
    entry_key,
    exact_records,
    export_csv,
    find_entries,
    matching_job,
    report_json,
)
from centauro_atlas_bridge.reading.canonical import ReadingError, reconstruct
from tests.reading.test_canonical import evidence, row


def test_catalog_collapses_reuse_but_separates_destinations_and_keeps_verified_job():
    profile, original, *_ = evidence()
    original |= {"created_at": "2026-01-01", "mode": "new"}
    reuse = original | {
        "job_id": "reused",
        "created_at": "2026-01-02",
        "mode": "reused",
    }
    failed = original | {
        "job_id": "failed",
        "created_at": "2026-01-03",
        "state": "failed",
    }
    other = original | {
        "profile": original["profile"] | {"destination_fingerprint": "another"}
    }
    entries = catalog([original, reuse, failed, other])
    assert len(entries) == 2
    entry = next(item for item in entries if len(item.jobs) == 3)
    assert entry.job["job_id"] == "reused"
    assert matching_job(entry, profile)["job_id"] == "reused"
    assert len(find_entries(entries, "AAPL 2025-01-02")) == 2
    assert find_entries(entries, "MSFT") == []
    assert find_entries(
        entries, "tesis", annotations={entry.key: {"tags": "tesis"}}
    ) == [entry]


def test_exports_preserve_large_ints_decimal_volume_filters_and_provenance():
    dataset = reconstruct(*evidence([[[row(2), row(3)]]]))
    bar = replace(dataset.bars[0], volume=2**60 + 1, close=102.1234567890123)
    dataset = replace(dataset, bars=(bar, dataset.bars[1]))
    data = export_csv(dataset, bar.timestamp.date(), bar.timestamp.date())
    records = list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
    assert len(records) == 1
    assert records[0]["volume"] == str(2**60 + 1)
    assert records[0]["close"] == "102.1234567890123"
    assert records[0]["timestamp_utc"].endswith("+00:00")
    report = json.loads(report_json(dataset))
    assert report["records"][0]["volume"] == 2**60 + 1
    assert report["snapshot_id"] == dataset.snapshot_id and report["captures"]
    assert "secret-api" not in data.decode() + json.dumps(report)


def test_empty_exports_have_headers_and_no_invented_records():
    dataset = reconstruct(*evidence([[[]]]))
    assert exact_records(dataset) == []
    assert len(export_csv(dataset).decode("utf-8-sig").splitlines()) == 1
    assert json.loads(report_json(dataset))["records"] == []


def test_notes_are_separate_persistent_and_detect_stale_writes(tmp_path):
    notebook = Notebook(tmp_path)
    assert notebook.all() == {} and not notebook.path.exists()
    key = entry_key(evidence()[1])
    saved = notebook.save(key, "Tesis", "demo, tesis", "Comparar la muestra.", True)
    assert Notebook(tmp_path).all()[key] == saved
    assert not (tmp_path / "jobs.sqlite3").exists()
    with pytest.raises(InputError, match="otra sesión"):
        notebook.save(key, "stale", "", "", False)
    notebook.save(key, "Tesis", "demo", "Revisado", False, previous=saved["updated_at"])
    assert notebook.all()[key]["note"] == "Revisado"
    with pytest.raises(InputError):
        notebook.save("../jobs", "", "", "", False)


def test_comparison_uses_intersection_and_normalizes_from_first_common_instant():
    a = reconstruct(*evidence([[[row(2, 100), row(3, 110), row(4, 120)]]]))
    b = replace(
        a,
        request=Request("MSFT", "2025-01-02", "2025-01-04"),
        extraction_id="other",
        bars=(replace(a.bars[1], close=200), replace(a.bars[2], close=220)),
    )
    result = comparison([a, b])
    assert len(result) == 2 and result.index[0].day == 3
    assert result.iloc[0].tolist() == [100, 100]
    assert result.iloc[1, 1] == pytest.approx(110)
    with pytest.raises(InputError, match="ajuste"):
        comparison([a, replace(b, request=replace(b.request, adjusted=False))])
    with pytest.raises(InputError, match="comparten"):
        comparison([a, replace(b, bars=())])
    with pytest.raises(InputError, match="cero"):
        comparison([a, replace(b, bars=(replace(b.bars[0], close=0),))])


def inspector_fixture(monkeypatch):
    profile, job, run, ledgers, docs = evidence()
    dataset = reconstruct(profile, job, run, ledgers, docs)
    client = mongomock.MongoClient()
    database = client[profile.database]
    database.ingestion_runs.insert_one(copy.deepcopy(run))
    database.ingestion_page_ledger.insert_many(copy.deepcopy(ledgers))
    database.raw_ingestion.insert_many(copy.deepcopy(docs))
    monkeypatch.setattr(inspector, "explicit_atlas_client", lambda _: client)
    return profile, job, dataset, database, docs


def test_inspector_reads_only_canonical_ids_without_writes_or_secrets(monkeypatch):
    profile, job, dataset, database, docs = inspector_fixture(monkeypatch)
    doc_id = str(docs[0]["_id"])
    database.raw_ingestion.update_one(
        {"_id": docs[0]["_id"]}, {"$set": {"private_field": profile.mongodb_uri}}
    )
    before = list(database.raw_ingestion.find())
    value = inspector.inspect_document(profile, job, dataset, doc_id)
    result = json.loads(value)
    assert result["payload"]["results"] == docs[0]["payload"]["results"]
    assert result["pagination"]["extraction_id"] == dataset.extraction_id
    assert profile.mongodb_uri not in value and "private_field" not in result
    assert list(database.raw_ingestion.find()) == before
    with pytest.raises(ReadingError, match="selection_mismatch"):
        inspector.inspect_document(profile, job, dataset, "unrelated-id")


def test_inspector_rejects_tampered_document_and_other_profile(monkeypatch):
    profile, job, dataset, database, docs = inspector_fixture(monkeypatch)
    doc_id = str(docs[0]["_id"])
    database.raw_ingestion.update_one(
        {"_id": docs[0]["_id"]}, {"$set": {"payload.results.0.c": 999}}
    )
    with pytest.raises(ReadingError):
        inspector.inspect_document(profile, job, dataset, doc_id)
    with pytest.raises(ReadingError, match="selection_mismatch"):
        inspector.inspect_document(
            replace(profile, database="other"), job, dataset, doc_id
        )


def test_inspector_errors_never_expose_connection_text(monkeypatch):
    profile, job, run, ledgers, docs = evidence()
    dataset = reconstruct(profile, job, run, ledgers, docs)

    def fail(_):
        raise RuntimeError(profile.mongodb_uri)

    monkeypatch.setattr(inspector, "explicit_atlas_client", fail)
    with pytest.raises(ReadingError) as error:
        inspector.inspect_document(profile, job, dataset, str(docs[0]["_id"]))
    assert str(error.value) == "read_failed"


def test_comparing_same_request_from_two_destinations_has_distinct_series():
    dataset = reconstruct(*evidence())
    other = replace(dataset, destination_fingerprint="other-destination")
    frame = comparison([dataset, other])
    assert len(frame.columns.unique()) == 2
