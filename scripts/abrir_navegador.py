"""Open the Windows browser once Streamlit is ready, without accessing secrets."""

import subprocess
import time
from urllib.error import URLError
from urllib.request import urlopen

HEALTH = "http://127.0.0.1:8504/_stcore/health"
URL = "http://127.0.0.1:8504/"


def wait_for_health(attempts: int = 40, interval: float = 0.5) -> bool:
    for _ in range(attempts):
        try:
            with urlopen(HEALTH, timeout=0.5) as result:  # fixed loopback only
                if result.status == 200:
                    return True
        except (OSError, URLError):
            pass
        time.sleep(interval)
    return False


def main() -> int:
    if not wait_for_health():
        print(f"Abra manualmente {URL} cuando el servidor este listo.")
        return 1
    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", f"Start-Process '{URL}'"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=8,
            check=False,
        )
        if result.returncode != 0:
            print(f"Abra {URL} en el navegador de Windows.")
            return 1
    except (OSError, subprocess.TimeoutExpired):
        print(f"Abra {URL} en el navegador de Windows.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
