"""Local foreground launcher. Secrets are requested without echo and never stored."""

import argparse
import getpass
import os
import socket
import subprocess
import sys
import tomllib
import warnings
from pathlib import Path

from centauro_atlas_bridge.application.models import InputError, load_profile
from centauro_atlas_bridge.application.state import default_state_dir

ROOT = Path(__file__).resolve().parents[1]


def hidden_input(prompt: str) -> str:
    # Refuse getpass's echoing fallback when no private terminal is available.
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        return getpass.getpass(prompt)


def port_available(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as candidate:
        if os.name != "nt":
            candidate.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            candidate.bind(("127.0.0.1", port))
        except OSError:
            return False
    return True


def supports_private_prompt(profile: Path) -> bool:
    """Check the public bindings before requesting credentials for the MVP."""
    try:
        data = tomllib.loads(profile.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return (
        data.get("massive_api_key_env") == "MASSIVE_API_KEY"
        and data.get("mongodb_uri_env") == "MONGODB_URI"
    )


def command(port: int, state_dir: Path, profile: Path | None) -> list[str]:
    result = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        str(ROOT / "dashboard.py"),
        "--server.address",
        "127.0.0.1",
        "--server.port",
        str(port),
        # This desktop checkout lives on WSL's Windows mount. Avoid recursive
        # file watching there; restart the local server after editing code.
        "--server.fileWatcherType",
        "none",
        "--",
        "--state-dir",
        str(state_dir),
    ]
    if profile is not None:
        result.extend(["--profile", str(profile)])
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8504)
    parser.add_argument("--state-dir", type=Path, default=None)
    parser.add_argument("--profile", type=Path, default=None)
    parser.add_argument("--prompt-credentials", action="store_true")
    args = parser.parse_args(argv)
    if not 1 <= args.port <= 65535:
        parser.error("El puerto debe estar entre 1 y 65535.")
    if args.prompt_credentials and args.profile is None:
        parser.error(
            "Indique --profile para introducir las credenciales del perfil local."
        )
    if not port_available(args.port):
        print(
            "El puerto ya está ocupado o no está disponible. Revise la instancia existente; no se iniciará otra."
        )
        return 2
    profile_path = args.profile.resolve() if args.profile else None
    # Reject alternative bindings before asking for secrets: otherwise the loader
    # could use older variables and silently ignore the credentials just entered.
    if args.prompt_credentials:
        if not supports_private_prompt(profile_path):
            print(
                "La entrada privada requiere un perfil TOML que use MASSIVE_API_KEY y MONGODB_URI; revise el archivo antes de continuar."
            )
            return 2
        try:
            massive_key = hidden_input("API key de Massive (oculta): ")
            mongodb_uri = hidden_input("URI completa de Atlas (oculta): ")
        except (getpass.GetPassWarning, EOFError, KeyboardInterrupt):
            print(
                "No se introdujeron credenciales: use una terminal local con entrada privada."
            )
            return 2
        os.environ.update(MASSIVE_API_KEY=massive_key, MONGODB_URI=mongodb_uri)
    if profile_path is not None:
        try:
            load_profile(profile_path)
        except InputError:
            print(
                "Perfil no disponible: revise el TOML público y las variables de credenciales; no se muestran sus valores."
            )
            return 2
    state_dir = (args.state_dir or default_state_dir()).expanduser().resolve()
    print(f"Centauro Bridge: http://127.0.0.1:{args.port}")
    print(f"Estado compartido con la CLI: {state_dir}")
    print("Mantenga esta terminal abierta. El arranque no inicia una extracción.")
    try:
        return subprocess.call(command(args.port, state_dir, profile_path), cwd=ROOT)
    except KeyboardInterrupt:
        return 130
    except OSError:
        print(
            "No se pudo iniciar Streamlit. Prepare primero las dependencias del proyecto."
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
