import json
import os
import sys
from pathlib import Path

import pytest
from streamlit.proto.TextInput_pb2 import TextInput
from streamlit.testing.v1 import AppTest

from centauro_atlas_bridge.application.models import Profile, Request
from centauro_atlas_bridge.application.state import State, now
from centauro_atlas_bridge.dashboard import app
from centauro_atlas_bridge.dashboard.session import DashboardSession
from centauro_atlas_bridge.ingestion.identity import build_extraction_id
from centauro_atlas_bridge.reading.canonical import ReadingError


class TestCore:
    __test__ = False

    def __init__(self, directory):
        self.state = State(directory)
        self.starts = 0
        self.resumes = 0
        self.unknown = False

    def start(self, profile, request):
        self.starts += 1
        if self.unknown:
            return {"status": "error", "diagnostic": {"code": "worker_start_unknown"}}
        job_id = f"job-{self.starts}"
        extraction_id = build_extraction_id(**request.public())
        self.state.add(
            {
                "job_id": job_id,
                "extraction_id": extraction_id,
                "profile": profile.public(),
                "request": request.public(),
                "state": "verified",
                "mode": "new",
                "execution_status": "completed",
                "storage_status": "completed",
                "verification_status": "verified",
                "created_at": now(),
                "updated_at": now(),
                "finished_at": now(),
                "result": {"bar_count": None},
                "diagnostic": None,
                "events": [],
                "capability": {"status": "unknown"},
            }
        )
        return {"status": "accepted", "job_id": job_id, "extraction_id": extraction_id}

    def resume(self, job_id, profile):
        self.resumes += 1
        return self.start(profile, Request(**self.state.get(job_id)["request"]))


def button(at, label):
    return next(value for value in at.button if value.label == label)


def field(at, label):
    return next(value for value in at.text_input if value.label == label)


def activate(at):
    at.radio(key="section").set_value("Conexiones").run()
    field(at, "Credencial de Massive").input("secret-api-sentinel")
    field(at, "URI de MongoDB Atlas").input(
        "mongodb://user:secret-uri-sentinel@localhost"
    )
    button(at, "Activar perfil en esta sesión").click().run()
    assert not at.exception


@pytest.fixture
def ui(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["dashboard.py"])
    core = TestCore(tmp_path)
    monkeypatch.setattr(app, "create_coordinator", lambda _: core)
    at = AppTest.from_file(
        Path(__file__).resolve().parents[2] / "dashboard.py", default_timeout=15
    ).run()
    assert not at.exception
    return at, core


def test_profile_is_explicit_session_only_and_password_inputs(ui):
    at, core = ui
    environment = dict(os.environ)
    activate(at)
    session = at.session_state["dashboard_session"]
    assert isinstance(session.profile, Profile)
    assert core.starts == 0
    assert dict(os.environ) == environment
    assert field(at, "Credencial de Massive").proto.type == TextInput.PASSWORD
    assert field(at, "URI de MongoDB Atlas").proto.type == TextInput.PASSWORD
    public = json.dumps(session.public()) + repr(session)
    visible = "\n".join(
        element.value
        for kind in (at.markdown, at.caption, at.success, at.info, at.error)
        for element in kind
    )
    for secret in ("secret-api-sentinel", "secret-uri-sentinel"):
        assert secret not in public + visible
        assert secret.encode() not in core.state.path.read_bytes()


def test_reruns_refresh_and_duplicate_submission_do_not_start_again(ui):
    at, core = ui
    activate(at)
    at.radio(key="section").set_value("Extracciones").run()
    at.run()
    assert core.starts == 0
    button(at, "Revisar solicitud").click().run()
    assert core.starts == 0
    button(at, "Iniciar extracción").click().run()
    assert not at.exception and not at.error
    assert core.starts == 1
    session = at.session_state["dashboard_session"]
    session.submit(
        core, session.nonce, request=Request("AAPL", "2025-01-02", "2025-01-03")
    )
    assert core.starts == 1
    at.run()
    button(at, "Actualizar estado").click().run()
    assert core.starts == 1
    assert button(at, "Iniciar extracción").disabled
    assert len(core.state.status()) == 1


def test_browser_session_refresh_retains_job_in_existing_state(ui):
    at, core = ui
    activate(at)
    at.radio(key="section").set_value("Extracciones").run()
    button(at, "Revisar solicitud").click().run()
    button(at, "Iniciar extracción").click().run()
    fresh = AppTest.from_file(
        Path(__file__).resolve().parents[2] / "dashboard.py", default_timeout=15
    ).run()
    fresh.radio(key="section").set_value("Actividad").run()
    assert (
        next(e for e in fresh.selectbox if e.label == "Trabajo guardado").value
        == "job-1"
    )
    assert any("job-1" in item.value for item in fresh.caption)
    assert core.starts == 1
    assert fresh.session_state["dashboard_session"].profile is None


def test_unknown_start_requires_explicit_status_check_before_retry(ui):
    at, core = ui
    activate(at)
    core.unknown = True
    at.radio(key="section").set_value("Extracciones").run()
    button(at, "Revisar solicitud").click().run()
    button(at, "Iniciar extracción").click().run()
    assert core.starts == 1
    assert button(at, "Preparar otra solicitud").disabled
    at.run()
    assert core.starts == 1
    button(at, "Consultar estado tras inicio incierto").click().run()
    assert not button(at, "Preparar otra solicitud").disabled
    button(at, "Preparar otra solicitud").click().run()
    assert core.starts == 1  # Preparing never sends.


def test_demo_walkthrough_filters_one_dataset_without_jobs(ui):
    at, core = ui
    button(at, "Explorar datos de prueba").click().run()
    assert at.radio(key="section").value == "Datos"
    assert not at.error and not at.exception
    assert len(at.dataframe[0].value) == 10
    assert any("DATOS DE PRUEBA" in item.value for item in at.warning)
    dataset = at.session_state["dataset"]
    assert dataset.request.ticker == "DEMO"
    next(
        value for value in at.date_input if value.label == "Mostrar desde (UTC)"
    ).set_value("2026-10-05").run()
    assert len(at.dataframe[0].value) == 8
    filtered = at.dataframe[0].value.copy()
    at.radio(key="chart_kind").set_value("Línea").run()
    assert at.dataframe[0].value.equals(filtered)
    metrics = {value.label: value.value for value in at.metric}
    assert metrics["Barras en la selección"] == "8"
    assert metrics["Total de barras leídas"] == "10"
    assert core.starts == 0 and core.state.status() == []


def test_demo_empty_interval_is_distinct_from_empty_extraction(ui):
    from dataclasses import replace

    at, core = ui
    button(at, "Explorar datos de prueba").click().run()
    next(
        value for value in at.date_input if value.label == "Mostrar desde (UTC)"
    ).set_value("2026-10-03")
    next(
        value for value in at.date_input if value.label == "Mostrar hasta (UTC)"
    ).set_value("2026-10-04").run()
    assert at.dataframe[0].value.empty
    assert any("No hay barras en este intervalo" in value.value for value in at.info)
    assert {value.label: value.value for value in at.metric}[
        "Total de barras leídas"
    ] == "10"
    at.session_state["dataset"] = replace(at.session_state["dataset"], bars=())
    at.run()
    assert not at.dataframe and not at.exception
    assert any("Extracción vacía válida" in value.value for value in at.info)
    assert {value.label: value.value for value in at.metric}[
        "Total de barras leídas"
    ] == "0"
    assert core.starts == 0


def test_packaged_logo_is_independent_of_working_directory(tmp_path, monkeypatch):
    from centauro_atlas_bridge.dashboard.appearance import logo_bytes

    monkeypatch.chdir(tmp_path)
    assert logo_bytes().startswith(b"\x89PNG\r\n\x1a\n")


def test_active_job_prevents_profile_reconfiguration(ui, monkeypatch):
    at, core = ui
    activate(at)
    profile = at.session_state["dashboard_session"].profile
    receipt = core.start(profile, Request("AAPL", "2025-01-02", "2025-01-03"))
    core.state.update(receipt["job_id"], state="executing", worker={})
    monkeypatch.setattr(
        "centauro_atlas_bridge.application.state.worker_alive", lambda _: None
    )
    at.run()
    assert button(at, "Activar perfil en esta sesión").disabled
    assert field(at, "URI de MongoDB Atlas").disabled
    with pytest.raises(ValueError, match="trabajo activo"):
        at.session_state["dashboard_session"].configure(profile, core)


def test_resume_is_only_dispatched_once_through_coordinator(ui):
    at, core = ui
    activate(at)
    session = at.session_state["dashboard_session"]
    core.start(session.profile, Request("AAPL", "2025-01-02", "2025-01-03"))
    core.state.update("job-1", state="failed")
    token = session.nonce
    session.submit(core, token, resume_id="job-1")
    session.submit(core, token, resume_id="job-1")
    assert core.resumes == 1
    assert isinstance(session, DashboardSession)


def test_saved_extraction_reads_only_on_request_and_clears_failed_snapshot(
    ui, monkeypatch
):
    at, core = ui
    activate(at)
    profile = at.session_state["dashboard_session"].profile
    dataset = app.demo_dataset()
    receipt = core.start(profile, dataset.request)
    calls = []

    def reader(actual_profile, actual_job):
        assert actual_profile == profile
        assert actual_job["job_id"] == receipt["job_id"]
        calls.append(actual_job["extraction_id"])
        if len(calls) > 1:
            raise ReadingError("missing_fragment")
        return dataset

    monkeypatch.setattr(app, "read_extraction", reader)
    at.radio(key="section").set_value("Datos").run()
    assert not calls and not at.dataframe
    button(at, "Verificar y abrir datos").click().run()
    assert len(at.dataframe[0].value) == 10
    at.run()
    assert len(calls) == 1 and core.starts == 1
    button(at, "Verificar y abrir datos").click().run()
    assert len(calls) == 2 and not at.dataframe
    assert any("fragmento" in message.value for message in at.error)
    assert core.state.get(receipt["job_id"])["result"]["bar_count"] is None


def test_library_groups_reused_jobs_and_notes_survive_new_session(ui):
    from centauro_atlas_bridge.dashboard.library import Notebook, entry_key

    at, core = ui
    activate(at)
    session = at.session_state["dashboard_session"]
    request = Request("AAPL", "2025-01-02", "2025-01-03")
    core.start(session.profile, request)
    core.start(session.profile, request)
    core.state.update("job-2", mode="reused")
    at.radio(key="section").set_value("Datos").run()
    selected = next(e for e in at.selectbox if e.label == "Conjunto guardado")
    assert len(selected.options) == 1
    assert any("2 trabajos" in e.value for e in at.caption)
    field(at, "Nombre del conjunto").input("Muestra para tesis")
    field(at, "Etiquetas").input("tesis, demo")
    at.text_area[0].input("Datos revisados para investigación.")
    button(at, "Guardar notas").click().run()
    assert not at.error
    key = entry_key(core.state.get("job-1"))
    assert Notebook(core.state.directory).all()[key]["title"] == "Muestra para tesis"
    at.radio(key="section").set_value("Investigación").run()
    assert any("al menos dos conjuntos" in e.value for e in at.info)
    assert core.starts == 2


def test_wizard_reviews_without_dispatch_and_uses_reviewed_request(ui):
    at, core = ui
    activate(at)
    at.radio(key="section").set_value("Extracciones").run()
    field(at, "Activo").input("MSFT")
    button(at, "Revisar solicitud").click().run()
    assert core.starts == 0
    assert at.session_state["extraction_draft"]["request"]["ticker"] == "MSFT"
    at.run()
    assert core.starts == 0
    button(at, "Iniciar extracción").click().run()
    assert core.state.get("job-1")["request"]["ticker"] == "MSFT"
    at.run()
    assert core.starts == 1


def test_reconfiguring_profile_clears_open_data_and_pending_request(ui, monkeypatch):
    at, core = ui
    activate(at)
    profile = at.session_state["dashboard_session"].profile
    dataset = app.demo_dataset()
    core.start(profile, dataset.request)
    monkeypatch.setattr(app, "read_extraction", lambda *_: dataset)
    at.radio(key="section").set_value("Datos").run()
    button(at, "Verificar y abrir datos").click().run()
    assert at.session_state["snapshots"]
    at.radio(key="section").set_value("Conexiones").run()
    field(at, "Base de datos").input("other_database")
    button(at, "Activar perfil en esta sesión").click().run()
    assert "snapshots" not in at.session_state
    at.radio(key="section").set_value("Datos").run()
    assert not at.dataframe and button(at, "Verificar y abrir datos").disabled


def test_exact_inspector_renders_int64_as_text_without_javascript_rounding(
    ui, monkeypatch
):
    from dataclasses import replace

    at, _ = ui
    dataset = app.demo_dataset()
    dataset = replace(dataset, bars=(replace(dataset.bars[0], volume=2**60 + 1),))
    monkeypatch.setattr(app, "demo_dataset", lambda: dataset)
    button(at, "Explorar datos de prueba").click().run()
    assert not at.exception and not at.error
    assert str(2**60 + 1) in at.code[0].value
    assert '"volume": 1152921504606846977' in at.code[0].value
