import json
import sqlite3
import subprocess
import sys
from dataclasses import asdict, replace

import pytest

from centauro_atlas_bridge.application.models import Request
from centauro_atlas_bridge.dashboard.library import Notebook, entry_key
from centauro_atlas_bridge.ingestion.identity import build_extraction_id
from centauro_atlas_bridge.reading.canonical import ReadingError, reconstruct
from centauro_atlas_bridge.research.analysis import AnalysisError
from centauro_atlas_bridge.research.laboratory import LaboratoryService, execution_json
from centauro_atlas_bridge.research.models import CaseConflict, CaseError
from centauro_atlas_bridge.research.service import CaseService
from centauro_atlas_bridge.research.store import CaseStore
from tests.reading.test_canonical import evidence, row


@pytest.fixture
def lab(tmp_path):
    source = evidence([[[row(2, 100), row(3, 110), row(4, 99)]]])
    profile, job, *_ = source
    dataset = reconstruct(*source)
    calls = []

    def reader(*_):
        calls.append("canonical")
        return dataset

    cases = CaseStore(tmp_path)
    service = CaseService(cases, lambda: [job], reader)
    case = cases.create("Caso", "Objetivo", "Nota privada fuera de exportación")
    case = service.link(
        case.case_id,
        case.revision,
        dataset.destination_fingerprint,
        dataset.extraction_id,
        profile,
    )
    calls.clear()
    return LaboratoryService(service), case, profile, dataset, calls, source


def calculate(lab):
    service, case, profile, *_ = lab
    return service.calculate(
        case.case_id,
        case.revision,
        tuple(r.identity for r in case.datasets),
        "2025-01-02",
        "2025-01-04",
        profile,
    )


def test_real_reader_contract_hash_stability_and_immutable_runs(lab):
    service, case, _, dataset, calls, _ = lab
    original = asdict(dataset)
    first, second = calculate(lab), calculate(lab)
    assert calls == ["canonical", "canonical"]
    assert first.analysis_run_id != second.analysis_run_id
    assert first.result == second.result
    assert first.result.series[0].cumulative_return.value == pytest.approx(-0.01)
    assert asdict(dataset) == original
    assert service.store.history(case.case_id) == []
    with sqlite3.connect(service.store.path) as db:
        assert db.execute("SELECT version FROM research_schema").fetchone() == (1,)
    saved = service.save(first)
    exported = json.loads(execution_json(saved))
    assert exported["execution"]["draft"]["analysis_run_id"] == first.analysis_run_id
    assert exported["execution"]["draft"]["verified_at"] == list(first.verified_at)
    assert (
        json.loads(execution_json(second))["execution"]["status"]
        == "computed_not_saved"
    )
    assert service.save(first) == saved
    service.save(second)
    assert len(service.store.history(case.case_id)) == 2
    assert service.cases.store.get(case.case_id) == case
    assert not (service.store.path.parent / "jobs.sqlite3").exists()


def test_v1_migration_preserves_annotations_cases_and_reopens_in_new_process(lab):
    service, case, _, _, _, source = lab
    notebook = Notebook(service.store.path.parent)
    notebook.save(entry_key(source[1]), "Anterior", "etiqueta", "Conservar", True)
    notes = notebook.all()
    with sqlite3.connect(service.store.path) as db:
        db.execute("PRAGMA user_version=7")
        before = {
            name: db.execute(f"SELECT * FROM {name}").fetchall()
            for name in ("annotations", "research_cases", "research_case_datasets")
        }
    draft = calculate(lab)
    run = service.save(draft)
    service.save(draft)
    with sqlite3.connect(service.store.path) as db:
        assert db.execute("SELECT version FROM research_schema").fetchone() == (2,)
        assert db.execute("PRAGMA user_version").fetchone() == (7,)
        for name, rows in before.items():
            assert db.execute(f"SELECT * FROM {name}").fetchall() == rows
    assert notebook.all() == notes
    code = "from dataclasses import asdict; import json,sys; from centauro_atlas_bridge.research.store import CaseStore; from centauro_atlas_bridge.research.laboratory import AnalysisStore; p=sys.argv[1]; cid=sys.argv[2]; print(json.dumps({'case':asdict(CaseStore(p).get(cid)),'run':asdict(AnalysisStore(p).history(cid)[0])},sort_keys=True))"
    reopened = json.loads(
        subprocess.check_output(
            [sys.executable, "-c", code, str(service.store.path.parent), case.case_id],
            text=True,
        )
    )
    assert reopened["case"] == json.loads(json.dumps(asdict(case)))
    assert reopened["run"] == json.loads(json.dumps(asdict(run)))
    # Old Notebook and CaseStore can still write on v2, without dropping history.
    service.cases.store.update(
        case.case_id,
        case.revision,
        title=case.title,
        objective=case.objective,
        notes="Nueva",
        status="active",
    )
    assert len(service.store.history(case.case_id)) == 1


def test_conflicts_before_after_read_and_before_save(lab):
    service, case, profile, dataset, calls, _ = lab
    with pytest.raises(CaseConflict):
        service.calculate(
            case.case_id,
            case.revision - 1,
            tuple(r.identity for r in case.datasets),
            "2025-01-02",
            "2025-01-04",
            profile,
        )
    assert not calls
    draft = calculate(lab)

    def concurrent(*_):
        service.cases.store.update(
            case.case_id,
            case.revision,
            title=case.title,
            objective=case.objective,
            notes="Otra sesión",
            status="active",
        )
        return dataset

    service.cases.reader = concurrent
    with pytest.raises(CaseConflict):
        calculate(lab)
    with pytest.raises(CaseConflict):
        service.save(draft)
    assert service.store.history(case.case_id) == []
    assert service.cases.store.get(case.case_id).notes == "Otra sesión"
    with sqlite3.connect(service.store.path) as db:
        assert db.execute("SELECT version FROM research_schema").fetchone() == (1,)


@pytest.mark.parametrize("field,value", [("snapshot_id", "b" * 64), ("captures", ())])
def test_snapshot_inconsistency_blocks_without_partial_results(lab, field, value):
    service, case, _, dataset, *_ = lab
    service.cases.reader = lambda *_: replace(dataset, **{field: value})
    with pytest.raises(AnalysisError, match="snapshot"):
        calculate(lab)
    assert service.store.history(case.case_id) == []


def test_reader_failure_archive_missing_and_no_profile(lab):
    service, case, profile, *_ = lab

    def failure(*_):
        raise ReadingError("read_failed")

    service.cases.reader = failure
    with pytest.raises(CaseError, match="Inaccesible"):
        calculate(lab)
    with pytest.raises(AnalysisError, match="perfil"):
        service.calculate(
            case.case_id, case.revision, (), "2025-01-02", "2025-01-04", None
        )
    with pytest.raises(AnalysisError, match="pertenece"):
        service.calculate(
            case.case_id,
            case.revision,
            (("e" * 64, "f" * 64),),
            "2025-01-02",
            "2025-01-04",
            profile,
        )
    archived = service.cases.store.update(
        case.case_id,
        case.revision,
        title=case.title,
        objective=case.objective,
        notes=case.notes,
        status="archived",
    )
    with pytest.raises(AnalysisError, match="archivado"):
        calculate((service, archived, profile))


def test_saved_history_checksums_caps_and_safe_payload(lab, monkeypatch):
    service, case, profile, *_ = lab
    first = calculate(lab)
    service.save(first)
    monkeypatch.setattr(
        "centauro_atlas_bridge.research.laboratory.MAX_RUNS_PER_CASE", 1
    )
    with pytest.raises(AnalysisError, match="Límite"):
        service.save(calculate(lab))
    assert len(service.store.history(case.case_id)) == 1
    with sqlite3.connect(service.store.path) as db:
        document = db.execute("SELECT document FROM analysis_runs").fetchone()[0]
        for excluded in (
            profile.mongodb_uri,
            profile.massive_api_key,
            case.notes,
            '"bars"',
            '"close"',
        ):
            assert excluded not in document
        db.execute(
            "UPDATE analysis_runs SET document=?",
            (document.replace('"normalized":100.0', '"normalized":123.0'),),
        )
    with pytest.raises(AnalysisError):
        service.store.history(case.case_id)


def test_future_and_invalid_schema_rejected_without_modifying(lab):
    service, case, *_ = lab
    service.save(calculate(lab))
    with sqlite3.connect(service.store.path) as db:
        db.execute("UPDATE research_schema SET version=3")
    before = service.store.path.read_bytes()
    with pytest.raises(CaseError, match="Versión"):
        service.store.history(case.case_id)
    assert service.store.path.read_bytes() == before


def test_four_canonical_opens_and_one_failure_aborts_all(lab):
    service, case, profile, original, calls, source = lab
    jobs = [source[1]]
    datasets = {original.extraction_id: original}

    def reader(_profile, job):
        calls.append(job["extraction_id"])
        return datasets[job["extraction_id"]]

    service.cases.reader = reader
    service.cases.jobs = lambda: jobs
    for index in range(1, 4):
        request = Request(
            f"TEST{index}", original.request.start_date, original.request.end_date
        )
        extraction = build_extraction_id(**request.public())
        datasets[extraction] = replace(
            original, extraction_id=extraction, request=request
        )
        jobs.append(
            source[1] | {"request": request.public(), "extraction_id": extraction}
        )
        case = service.cases.link(
            case.case_id,
            case.revision,
            original.destination_fingerprint,
            extraction,
            profile,
        )
    calls.clear()
    draft = calculate((service, case, profile))
    assert len(calls) == len(draft.result.series) == 4
    assert not service.store.history(case.case_id)
    calls.clear()

    def failed_second(profile, job):
        if calls:
            raise ReadingError("invalid_evidence")
        return reader(profile, job)

    service.cases.reader = failed_second
    with pytest.raises(CaseError, match="No verificado"):
        calculate((service, case, profile))
    assert not service.store.history(case.case_id)
    assert len(service.cases.store.get(case.case_id).datasets) == 4
