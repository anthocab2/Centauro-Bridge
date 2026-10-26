"""Private-free browser opener: bounded health polling and safe localhost URL."""

import importlib.util
from pathlib import Path
from types import SimpleNamespace

PATH = Path(__file__).resolve().parents[2] / "scripts" / "abrir_navegador.py"
SPEC = importlib.util.spec_from_file_location("cb_open_browser", PATH)
browser = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(browser)


class Healthy:
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


def test_health_probes_fixed_loopback_without_secrets(monkeypatch):
    calls = []

    def success(url, timeout):
        calls.append((url, timeout))
        return Healthy()

    monkeypatch.setattr(browser, "urlopen", success)
    assert browser.wait_for_health(attempts=3, interval=0) is True
    assert calls == [("http://127.0.0.1:8504/_stcore/health", 0.5)]


def test_unhealthy_does_not_open_browser(monkeypatch):
    monkeypatch.setattr(browser, "wait_for_health", lambda: False)
    calls = []
    monkeypatch.setattr(
        browser.subprocess, "run", lambda *args, **kwargs: calls.append(args)
    )
    assert browser.main() == 1
    assert calls == []


def test_healthy_opens_windows_browser_without_running_extractions(monkeypatch):
    monkeypatch.setattr(browser, "wait_for_health", lambda: True)
    calls = []

    def opened(argv, **kwargs):
        calls.append((argv, kwargs))
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(browser.subprocess, "run", opened)
    assert browser.main() == 0
    assert len(calls) == 1
    argv = calls[0][0]
    assert argv[:2] == ["powershell.exe", "-NoProfile"]
    assert "http://127.0.0.1:8504/" in argv[-1]
    assert "MONGODB_URI" not in str(calls)
    assert "MASSIVE_API_KEY" not in str(calls)


def test_windows_browser_failure_is_reported(monkeypatch, capsys):
    monkeypatch.setattr(browser, "wait_for_health", lambda: True)
    monkeypatch.setattr(
        browser.subprocess, "run", lambda *args, **kwargs: SimpleNamespace(returncode=1)
    )
    assert browser.main() == 1
    assert "http://127.0.0.1:8504/" in capsys.readouterr().out


def test_windows_browser_timeout_is_reported(monkeypatch, capsys):
    monkeypatch.setattr(browser, "wait_for_health", lambda: True)

    def timed_out(*args, **kwargs):
        raise browser.subprocess.TimeoutExpired("powershell.exe", 8)

    monkeypatch.setattr(browser.subprocess, "run", timed_out)
    assert browser.main() == 1
    assert "http://127.0.0.1:8504/" in capsys.readouterr().out
