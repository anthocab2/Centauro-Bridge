import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

from centauro_atlas_bridge.application.models import Request
from centauro_atlas_bridge.dashboard import app
from centauro_atlas_bridge.reading.canonical import ReadingError, reconstruct
from centauro_atlas_bridge.research.store import CaseStore
from tests.dashboard.test_app import TestCore, button
from tests.reading.test_canonical import evidence


def setup_ui(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["dashboard.py"])
    core = TestCore(tmp_path)
    monkeypatch.setattr(app, "create_coordinator", lambda _: core)
    source = evidence()
    profile, job, *_ = source
    dataset = reconstruct(*source)
    monkeypatch.setattr(app, "read_extraction", lambda *_: dataset)
    core.start(profile, Request(**job["request"]))
    entry = Path(__file__).resolve().parents[2] / "dashboard.py"
    at = AppTest.from_file(entry, default_timeout=15).run()
    at.session_state["dashboard_session"].profile = profile
    at.radio(key="section").set_value("Expedientes").run()
    return at, core, entry


def create_case(at):
    at.text_input(key="case_new_title").input("Estudio AAPL")
    at.text_area(key="case_new_objective").input("Conservar referencias")
    at.text_area(key="case_new_notes").input("Notas de prueba controlada")
    button(at, "Crear expediente").click().run()
    assert not at.exception and not at.error


def test_create_link_restart_open_failure_and_no_new_extractions(tmp_path, monkeypatch):
    at, core, entry = setup_ui(tmp_path, monkeypatch)
    create_case(at)
    assert "guardado" in at.success[0].value
    button(at, "Elegir datasets en Mis datos").click().run()
    button(at, "Verificar y vincular al expediente").click().run()
    assert not at.exception and not at.error
    case = CaseStore(tmp_path).list()[0]
    assert len(case.datasets) == 1
    assert any("no verificado en esta apertura" in value.value for value in at.info)
    button(at, "Abrir y verificar datos").click().run()
    assert any("Verificado en esta apertura" in value.value for value in at.success)
    button(at, "Reabrir versión guardada").click().run()
    assert not any("Verificado en esta apertura" in value.value for value in at.success)
    fresh = AppTest.from_file(entry, default_timeout=15).run()
    fresh.radio(key="section").set_value("Expedientes").run()
    assert fresh.text_area(key="case_edit_notes").value == case.notes
    assert button(fresh, "Abrir y verificar datos").disabled
    assert any("activa el perfil original" in value.value for value in fresh.info)
    fresh.session_state["dashboard_session"].profile = at.session_state[
        "dashboard_session"
    ].profile
    fresh.run()

    def fail(*_):
        raise ReadingError("invalid_evidence")

    monkeypatch.setattr(app, "read_extraction", fail)
    button(fresh, "Abrir y verificar datos").click().run()
    assert any("No verificado" in value.value for value in fresh.warning)
    assert not fresh.exception and CaseStore(tmp_path).get(case.case_id) == case
    assert core.starts == 1 and core.resumes == 0


def test_validation_and_concurrency_keep_draft_and_show_explanation(
    tmp_path, monkeypatch
):
    at, _, _ = setup_ui(tmp_path, monkeypatch)
    at.text_input(key="case_new_title").input("Conservar borrador")
    at.text_area(key="case_new_notes").input("No perder esta nota")
    button(at, "Crear expediente").click().run()
    assert (
        at.error and at.text_area(key="case_new_notes").value == "No perder esta nota"
    )
    create_case(at)
    store = CaseStore(tmp_path)
    case = store.list()[0]
    store.update(
        case.case_id,
        case.revision,
        title="Edición externa",
        objective=case.objective,
        notes="Ganadora",
        status="active",
    )
    at.text_area(key="case_edit_notes").input("Mi borrador local")
    button(at, "Guardar expediente").click().run()
    assert not at.exception
    assert any("otra sesión" in value.value for value in at.error)
    assert at.text_area(key="case_edit_notes").value == "Mi borrador local"
    assert store.get(case.case_id).notes == "Ganadora"


def test_missing_reference_stays_visible_and_unlink_does_not_remove_jobs(
    tmp_path, monkeypatch
):
    at, core, _ = setup_ui(tmp_path, monkeypatch)
    create_case(at)
    button(at, "Elegir datasets en Mis datos").click().run()
    button(at, "Verificar y vincular al expediente").click().run()
    button(at, "Abrir y verificar datos").click().run()
    assert at.dataframe
    monkeypatch.setattr(core.state, "status", list)
    at.run()
    assert any("No disponible" in value.value for value in at.info)
    assert button(at, "Abrir y verificar datos").disabled
    assert not at.dataframe
    assert not any("Verificado en esta apertura" in value.value for value in at.success)
    button(at, "Desvincular del expediente").click().run()
    assert not at.exception and CaseStore(tmp_path).list()[0].datasets == ()
    assert len(core.state.path.read_bytes()) > 0 and core.starts == 1
