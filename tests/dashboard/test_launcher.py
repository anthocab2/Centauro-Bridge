import getpass
import importlib.util
import os
import socket
import warnings
from pathlib import Path

import pytest

PATH = Path(__file__).resolve().parents[2] / "scripts" / "start_dashboard.py"
SPEC = importlib.util.spec_from_file_location("centauro_launcher", PATH)
launcher = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(launcher)


@pytest.mark.skipif(os.name == "nt", reason="Linux desktop launcher socket lifecycle")
def test_port_probe_rejects_listener_but_allows_clean_restart():
    with socket.socket() as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(("127.0.0.1", 0))
        port = server.getsockname()[1]
        server.listen()
        assert not launcher.port_available(port)
        with socket.create_connection(("127.0.0.1", port)) as client:
            peer, _ = server.accept()
            peer.close()
            assert client.recv(1) == b""
    assert launcher.port_available(port)


def test_launcher_uses_exact_port_state_and_no_secret_arguments():
    args = launcher.command(8504, Path("/public/state"), Path("/public/profile.toml"))
    assert args[args.index("--server.port") + 1] == "8504"
    assert args[args.index("--server.address") + 1] == "127.0.0.1"
    assert args[args.index("--server.fileWatcherType") + 1] == "none"
    assert Path(args[args.index("--state-dir") + 1]) == Path("/public/state")
    assert Path(args[args.index("--profile") + 1]) == Path("/public/profile.toml")
    assert args.index("--") < args.index("--state-dir")


def test_occupied_port_never_starts_another_server(monkeypatch, capsys):
    monkeypatch.setattr(launcher, "port_available", lambda _: False)
    calls = []
    monkeypatch.setattr(launcher.subprocess, "call", lambda *a, **k: calls.append(a))
    assert launcher.main([]) == 2
    assert not calls
    assert "ocupado" in capsys.readouterr().out


def test_hidden_input_refuses_echoing_fallback(monkeypatch):
    def unsafe_input(_):
        warnings.warn("echoing fallback", getpass.GetPassWarning, stacklevel=1)
        pytest.fail("Must stop before accepting input with echo")

    monkeypatch.setattr(launcher.getpass, "getpass", unsafe_input)
    with pytest.raises(getpass.GetPassWarning):
        launcher.hidden_input("Private: ")


def test_launcher_validates_profile_without_exposing_values(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.setattr(launcher, "port_available", lambda _: True)
    profile = tmp_path / "public.toml"
    profile.write_text('invalid = "private-sentinel"\n')
    called = []
    monkeypatch.setattr(launcher.subprocess, "call", lambda *a, **k: called.append(a))
    assert launcher.main(["--profile", str(profile)]) == 2
    assert not called
    assert "private-sentinel" not in capsys.readouterr().out


@pytest.mark.parametrize("existing_alternative_credentials", [False, True])
def test_private_prompt_rejects_alternative_bindings_before_asking_for_secrets(
    tmp_path, monkeypatch, capsys, existing_alternative_credentials
):
    monkeypatch.setattr(launcher, "port_available", lambda _: True)
    profile = tmp_path / "public.toml"
    profile.write_text(
        'massive_api_key_env = "OTHER_KEY"\nmongodb_uri_env = "OTHER_URI"\n'
    )
    if existing_alternative_credentials:
        monkeypatch.setenv("OTHER_KEY", "old-private-key-sentinel")
        monkeypatch.setenv("OTHER_URI", "mongodb://user:old-private-uri@other.invalid")
    else:
        monkeypatch.delenv("OTHER_KEY", raising=False)
        monkeypatch.delenv("OTHER_URI", raising=False)
    calls = []
    monkeypatch.setattr(launcher, "hidden_input", lambda _: calls.append("prompt"))
    monkeypatch.setattr(
        launcher.subprocess, "call", lambda *a, **k: calls.append("launch")
    )

    assert launcher.main(["--profile", str(profile), "--prompt-credentials"]) == 2
    assert not calls
    output = capsys.readouterr().out
    assert "MASSIVE_API_KEY" in output and "MONGODB_URI" in output
    assert "old-private" not in output and "other.invalid" not in output
