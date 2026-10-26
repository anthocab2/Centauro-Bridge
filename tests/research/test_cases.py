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
from centauro_atlas_bridge.research.models import (
    CaseConflict,
    CaseError,
    CaseValidationError,
    export_case,
)
from centauro_atlas_bridge.research.service import CaseService, CaseUnavailable
from centauro_atlas_bridge.research.store import CaseStore
from tests.reading.test_canonical import evidence


@pytest.fixture
def research(tmp_path):
    source = evidence()
    profile, job, *_ = source
    dataset = reconstruct(*source)
    jobs, calls = [job], []
    datasets = {(dataset.destination_fingerprint, dataset.extraction_id): dataset}

    def reader(selected_profile, selected_job):
        key = (
            selected_profile.public()["destination_fingerprint"],
            selected_job["extraction_id"],
        )
        calls.append(key)
        return datasets[key]

    store = CaseStore(tmp_path)
    service = CaseService(store, lambda: jobs, reader)
    return store, service, profile, job, dataset, jobs, datasets, calls


def test_create_empty_edit_archive_reopen_and_no_jobs_file(tmp_path):
    store = CaseStore(tmp_path)
    assert store.list() == [] and not store.path.exists()
    case = store.create("Mi estudio", "Comparar una ventana observada", "Nota local")
    second = store.create("Mi estudio", "Otra pregunta")
    assert case.case_id != second.case_id and len(case.case_id) == 32
    assert case.schema_version == case.revision == 1 and case.datasets == ()
    edited = store.update(
        case.case_id,
        case.revision,
        title="O'Brien",
        objective="Revisión",
        notes="Texto\ncon líneas",
        status="archived",
    )
    assert edited.revision == 2 and edited.created_at == case.created_at
    assert CaseStore(tmp_path).get(case.case_id) == edited
    assert not (tmp_path / "jobs.sqlite3").exists()
    assert Notebook(tmp_path).all() == {}


def test_add_four_deduplicate_remove_order_and_other_cases(research):
    store, service, profile, job, dataset, jobs, datasets, calls = research
    case = store.create("Estudio", "Cuatro referencias")
    identities = []
    for i in range(5):
        request = Request("AAPL", f"2025-01-{i + 2:02}", "2025-01-10")
        extraction = build_extraction_id(**request.public())
        item = replace(dataset, request=request, extraction_id=extraction)
        jobs.append(job | {"extraction_id": extraction, "request": request.public()})
        identity = item.destination_fingerprint, extraction
        datasets[identity] = item
        identities.append(identity)
        if i < 4:
            case = service.link(case.case_id, case.revision, *identity, profile)
        else:
            with pytest.raises(CaseError, match="cuatro"):
                service.link(case.case_id, case.revision, *identity, profile)
    assert len(calls) == 4
    assert [ref.identity for ref in case.datasets] == identities[:4]
    duplicate = service.link(case.case_id, case.revision, *identities[0], profile)
    assert duplicate == case and len(calls) == 4
    case = store.unlink(case.case_id, case.revision, *identities[1])
    case = service.link(case.case_id, case.revision, *identities[4], profile)
    assert [ref.identity for ref in case.datasets] == [
        identities[i] for i in (0, 2, 3, 4)
    ]
    other = store.create("Otro", "Puede usar el mismo dataset")
    other = service.link(other.case_id, other.revision, *identities[0], profile)
    assert len(other.datasets) == 1 and len(store.get(case.case_id).datasets) == 4


def test_same_ticker_other_destination_is_distinct_and_never_crosses(research):
    store, service, profile, job, dataset, jobs, datasets, calls = research
    case = store.create("Identidades", "Conservar destinos")
    case = service.link(
        case.case_id,
        case.revision,
        dataset.destination_fingerprint,
        dataset.extraction_id,
        profile,
    )
    other_profile = replace(profile, database="other_db")
    target = other_profile.public()["destination_fingerprint"]
    other = replace(dataset, destination_fingerprint=target)
    jobs.append(job | {"profile": other_profile.public()})
    datasets[(target, dataset.extraction_id)] = other
    case = service.link(
        case.case_id, case.revision, target, dataset.extraction_id, other_profile
    )
    assert len(case.datasets) == 2
    assert case.datasets[0].ticker == case.datasets[1].ticker
    before = len(calls)
    assert (
        service.resolve(target, dataset.extraction_id, profile).state
        == "other_destination"
    )
    with pytest.raises(CaseUnavailable, match="Otro destino"):
        service.open(target, dataset.extraction_id, profile)
    assert len(calls) == before


def test_concurrent_edit_and_link_after_slow_read_do_not_lose_changes(research):
    store, service, profile, _job, dataset, *_ = research
    case = store.create("Inicial", "Pregunta")
    other = CaseStore(store.path.parent)
    other.update(
        case.case_id,
        1,
        title="Otra sesión",
        objective="Pregunta",
        notes="Conservar",
        status="active",
    )
    with pytest.raises(CaseConflict):
        store.update(
            case.case_id,
            1,
            title="Viejo",
            objective="Pregunta",
            notes="",
            status="active",
        )
    current = store.get(case.case_id)

    def concurrent_reader(*_):
        other.update(
            current.case_id,
            current.revision,
            title="Mientras leía",
            objective="Pregunta",
            notes="Conservar",
            status="active",
        )
        return dataset

    service.reader = concurrent_reader
    with pytest.raises(CaseConflict):
        service.link(
            current.case_id,
            current.revision,
            dataset.destination_fingerprint,
            dataset.extraction_id,
            profile,
        )
    actual = store.get(case.case_id)
    assert (
        actual.title == "Mientras leía"
        and actual.notes == "Conservar"
        and actual.datasets == ()
    )


def test_legacy_annotations_migrate_idempotently_and_reopen_in_new_process(tmp_path):
    notebook = Notebook(tmp_path)
    key = entry_key(evidence()[1])
    saved = notebook.save(key, "Nota anterior", "tema", "No perder", True)
    with sqlite3.connect(notebook.path) as db:
        db.execute("PRAGMA user_version=7")
        original = db.execute("SELECT * FROM annotations").fetchall()
    store = CaseStore(tmp_path)
    assert store.list() == [] and Notebook(tmp_path).all()[key] == saved
    case = store.create("Persistente", "Reabrir después del proceso", "Conservado")
    store.update(
        case.case_id,
        1,
        title=case.title,
        objective=case.objective,
        notes=case.notes,
        status="active",
    )
    with sqlite3.connect(notebook.path) as db:
        assert db.execute("SELECT * FROM annotations").fetchall() == original
        assert db.execute("PRAGMA user_version").fetchone()[0] == 7
        assert db.execute("SELECT version FROM research_schema").fetchall() == [(1,)]
    code = "import sys,json; from dataclasses import asdict; from centauro_atlas_bridge.research.store import CaseStore; from centauro_atlas_bridge.dashboard.library import Notebook; print(json.dumps({'case':asdict(CaseStore(sys.argv[1]).get(sys.argv[2])),'notes':Notebook(__import__('pathlib').Path(sys.argv[1])).all()}))"
    result = subprocess.run(
        [sys.executable, "-c", code, str(tmp_path), case.case_id],
        capture_output=True,
        text=True,
        check=True,
    )
    reopened = json.loads(result.stdout)
    assert (
        reopened["case"]["notes"] == "Conservado" and reopened["case"]["revision"] == 2
    )
    assert reopened["notes"][key] == saved
    notebook.save(
        key, "Título nuevo", "tema", "Nota editada", True, previous=saved["updated_at"]
    )
    assert store.get(case.case_id).notes == "Conservado"


@pytest.mark.parametrize(
    "value",
    [
        "",
        "x" * 101,
        "<script>alert(1)</script>",
        "hello\x00",
        "texto\u202e",
        "mongodb+srv://user:secret@cluster",
        "api_key=private",
        "AbCdEfGhIjKlMnOpQrStUvWxYz123456789",
    ],
)
def test_invalid_text_never_creates_store_or_echoes_input(tmp_path, value):
    store = CaseStore(tmp_path)
    with pytest.raises(CaseValidationError) as error:
        store.create(value, "Objetivo")
    assert value not in str(error.value) if value else True
    assert not store.path.exists()


def test_backend_validates_other_fields_ids_revision_and_unknown_metadata(research):
    store, service, profile, _job, dataset, *rest = research
    for fields in [
        {"objective": ""},
        {"objective": "x" * 1201},
        {"notes": "x" * 4001},
        {"notes": "https://server.invalid/?token=secret"},
    ]:
        with pytest.raises(CaseValidationError):
            store.create(
                **({"title": "Título", "objective": "Objetivo", "notes": ""} | fields)
            )
    case = store.create("Bien", "Objetivo")
    for bad in ["' OR 1=1", "mongodb://secret@host", "a" * 10000, None]:
        with pytest.raises(CaseError):
            service.link(case.case_id, 1, bad, dataset.extraction_id, profile)
    for revision in [True, 0, -1, "1"]:
        with pytest.raises(CaseError):
            store.update(
                case.case_id,
                revision,
                title="Bien",
                objective="Objetivo",
                notes="",
                status="active",
            )
    with pytest.raises(TypeError):
        service.link(
            case.case_id,
            1,
            dataset.destination_fingerprint,
            dataset.extraction_id,
            profile,
            ticker="FORGED",
        )
    assert not rest[-1] and store.get(case.case_id) == case


def test_unavailable_and_unverified_refs_preserved_without_false_verification(research):
    store, service, profile, job, dataset, jobs, _datasets, _calls = research
    case = store.create("Referencias", "Comprobar estados")
    case = service.link(
        case.case_id, 1, dataset.destination_fingerprint, dataset.extraction_id, profile
    )
    ref = case.datasets[0]
    assert service.resolve(*ref.identity, profile).state == "not_verified"
    assert service.resolve(*ref.identity, None).state == "not_verified"
    jobs[0] = job | {"state": "failed"}
    assert service.resolve(*ref.identity, profile).job is None
    jobs.clear()
    assert service.resolve(*ref.identity, profile).state == "missing"
    assert CaseStore(store.path.parent).get(case.case_id) == case


@pytest.mark.parametrize(
    "failure,state",
    [
        (ReadingError("invalid_evidence"), "not_verified"),
        (ReadingError("read_failed"), "inaccessible"),
        (RuntimeError("mongodb://user:SECRET@host"), "not_verified"),
    ],
)
def test_reader_errors_never_persist_ref_or_leak_secrets(research, failure, state):
    store, service, profile, _job, dataset, *_ = research
    case = store.create("Error", "Sin falsos verificados")

    def fail(*_):
        raise failure

    service.reader = fail
    with pytest.raises(CaseUnavailable) as error:
        service.link(
            case.case_id,
            1,
            dataset.destination_fingerprint,
            dataset.extraction_id,
            profile,
        )
    assert error.value.state == state and "SECRET" not in str(error.value)
    assert store.get(case.case_id) == case


def test_reader_mismatch_and_archived_case_reject_link(research):
    store, service, profile, _job, dataset, *_ = research
    case = store.create("Aislado", "Validar lector")
    service.reader = lambda *_: replace(dataset, destination_fingerprint="f" * 64)
    with pytest.raises(CaseUnavailable):
        service.link(
            case.case_id,
            1,
            dataset.destination_fingerprint,
            dataset.extraction_id,
            profile,
        )
    case = store.update(
        case.case_id,
        1,
        title=case.title,
        objective=case.objective,
        notes="",
        status="archived",
    )
    with pytest.raises(CaseError, match="Reactiva"):
        service.link(
            case.case_id,
            case.revision,
            dataset.destination_fingerprint,
            dataset.extraction_id,
            profile,
        )


def test_export_is_stable_and_excludes_all_authored_text_bars_and_configuration(
    research,
):
    store, service, profile, _job, dataset, *_ = research
    case = store.create("Nombre privado", "Objetivo privado", "Nota privada")
    case = service.link(
        case.case_id, 1, dataset.destination_fingerprint, dataset.extraction_id, profile
    )
    first = export_case(case)
    assert first == export_case(CaseStore(store.path.parent).get(case.case_id))
    decoded = json.loads(first)
    assert decoded["datasets"][0]["snapshot_id"] == dataset.snapshot_id
    for excluded in [
        case.title,
        case.objective,
        case.notes,
        profile.mongodb_uri,
        profile.massive_api_key,
        profile.database,
        '"bars":',
        '"records":',
    ]:
        assert excluded not in first.decode()
    persisted = store.path.read_bytes()
    assert (
        profile.massive_api_key.encode() not in persisted
        and profile.mongodb_uri.encode() not in persisted
    )
    assert "bars" not in asdict(case.datasets[0])


def test_future_schema_is_rejected_without_modification(tmp_path):
    store = CaseStore(tmp_path)
    store.create("Caso", "Objetivo")
    with sqlite3.connect(store.path) as db:
        db.execute("UPDATE research_schema SET version=99")
    before = store.path.read_bytes()
    with pytest.raises(CaseError, match="Versión"):
        store.list()
    with pytest.raises(CaseError, match="Versión"):
        store.create("Otro", "Objetivo")
    assert store.path.read_bytes() == before


def test_nonexistent_update_does_not_leave_empty_database(tmp_path):
    store = CaseStore(tmp_path)
    with pytest.raises(CaseError):
        store.update(
            "a" * 32, 1, title="Caso", objective="Objetivo", notes="", status="active"
        )
    assert not store.path.exists()
