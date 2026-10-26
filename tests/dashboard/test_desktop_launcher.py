"""Offline contract tests for the desktop entry point."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_windows_launcher_keeps_same_distribution_and_no_secrets():
    data = (ROOT / "Iniciar-Centauro-Bridge.cmd").read_text(encoding="utf-8")
    assert "Ubuntu-24.04" in data
    assert '"%LOCALAPPDATA%"' in data
    assert '"%~dp0"' in data
    assert "wsl.exe" in data
    assert "MONGODB_URI=" not in data
    assert "MASSIVE_API_KEY=" not in data


def test_wsl_launcher_uses_working_runtime_and_stable_state():
    data = (ROOT / "scripts/abrir_centauro_wsl.sh").read_text(encoding="utf-8")
    assert ".venv/bin/python" in data
    assert '"$STATE_DIR"' in data
    assert "start_dashboard.py" in data
    assert "--state-dir" in data
    assert "--port 8504" in data
    assert "kill -9" not in data
    assert "rm -f" not in data
    assert "MONGODB_URI" not in data
    assert "MASSIVE_API_KEY" not in data
