import json
import os
import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

from centauro_atlas_bridge.dashboard import app
from centauro_atlas_bridge.dashboard.connection_help import diagnostic_rows
from tests.dashboard.test_app import TestCore, button, field


def local_ui(tmp_path, monkeypatch):
    profile = tmp_path / "public.toml"
    profile.write_text(
        'profile_id="mvp"\nprovider="massive"\ndestination="atlas"\n'
        'destination_id="centauro-bridge-mvp"\ndatabase="centauro_bridge_mvp"\n'
        'massive_api_key_env="MASSIVE_API_KEY"\nmongodb_uri_env="MONGODB_URI"\n'
    )
    monkeypatch.setenv("MASSIVE_API_KEY", "local-api-sentinel")
    monkeypatch.setenv("MONGODB_URI", "mongodb://user:local-uri-sentinel@localhost")
    monkeypatch.setattr(sys, "argv", ["dashboard.py", "--profile", str(profile)])
    core = TestCore(tmp_path / "state")
    monkeypatch.setattr(app, "create_coordinator", lambda _: core)
    entry = Path(__file__).resolve().parents[2] / "dashboard.py"
    at = AppTest.from_file(entry, default_timeout=15).run()
    at.radio(key="section").set_value("Conexiones").run()
    return at, core, entry


def test_local_profile_is_explicit_recoverable_and_does_not_fill_inputs(
    tmp_path, monkeypatch
):
    at, core, entry = local_ui(tmp_path, monkeypatch)
    before = dict(os.environ)
    assert at.session_state["dashboard_session"].profile is None
    assert core.starts == 0
    button(at, "Usar perfil local").click().run()
    assert not at.exception and not at.error
    session = at.session_state["dashboard_session"]
    assert session.profile.destination_id == "centauro-bridge-mvp"
    assert field(at, "Credencial de Massive").value == ""
    assert field(at, "URI de MongoDB Atlas").value == ""
    visible = " ".join(
        str(e.value)
        for elements in (at.markdown, at.caption, at.success, at.error)
        for e in elements
    )
    public = json.dumps(session.public()) + repr(session) + visible
    for secret in ("local-api-sentinel", "local-uri-sentinel"):
        assert secret not in public
        assert secret.encode() not in core.state.path.read_bytes()
    assert dict(os.environ) == before
    assert core.starts == 0
    fresh = AppTest.from_file(entry, default_timeout=15).run()
    fresh.radio(key="section").set_value("Conexiones").run()
    assert fresh.session_state["dashboard_session"].profile is None
    button(fresh, "Usar perfil local").click().run()
    assert (
        fresh.session_state["dashboard_session"].profile.public()
        == session.profile.public()
    )
    assert core.starts == 0


def test_local_profile_reconfiguration_is_disabled_for_active_work(
    tmp_path, monkeypatch
):
    at, core, _ = local_ui(tmp_path, monkeypatch)
    # Avoid faking a process identity: the UI receives the same public active-job view.
    monkeypatch.setattr(core.state, "status", lambda: [{"state": "executing"}])
    at.run()
    assert button(at, "Usar perfil local").disabled
    assert at.session_state["dashboard_session"].profile is None
    assert core.starts == 0


def test_missing_local_secret_is_reported_without_secret_output(tmp_path, monkeypatch):
    at, core, _ = local_ui(tmp_path, monkeypatch)
    monkeypatch.delenv("MONGODB_URI")
    button(at, "Usar perfil local").click().run()
    assert not at.exception
    assert at.session_state["dashboard_session"].profile is None
    assert any("No se pudo cargar" in e.value for e in at.error)
    assert core.starts == 0


def test_stored_diagnostic_details_are_allowlisted():
    secret = "mongodb://user:private-sentinel@private-host/"
    rows = diagnostic_rows(
        {
            "stage": "atlas_checkpoint_read",
            "exception_type": "ServerSelectionTimeoutError",
            "cause_types": [secret, "AutoReconnect"],
            "timeout": True,
            "signals": [secret, "ssl_tlsv1_alert_internal_error"],
            "raw": secret,
        }
    )
    assert any("checkpoint" in row for row in rows)
    assert any("ServerSelectionTimeoutError" in row for row in rows)
    assert secret not in " ".join(rows)
    assert (
        diagnostic_rows({"stage": secret, "exception_type": secret, "timeout": secret})
        == []
    )
