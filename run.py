from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import httpx

from app.config import API_HOST, API_PORT, UI_HOST, UI_PORT, get_lan_ip

ROOT_DIR = Path(__file__).resolve().parent


def wait_for_api(url: str, timeout_seconds: float = 20.0) -> bool:
    deadline = time.time() + timeout_seconds
    while time.time() < deadline:
        try:
            resp = httpx.get(url, timeout=1.5)
            if resp.status_code == 200:
                return True
        except Exception:
            pass
        time.sleep(0.4)
    return False


def main() -> int:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT_DIR)
    env.setdefault("INTRASOCIAL_API_URL", f"http://127.0.0.1:{API_PORT}/api/v1")

    api_cmd = [
        sys.executable,
        "-m",
        "uvicorn",
        "app.api:app",
        "--host",
        API_HOST,
        "--port",
        str(API_PORT),
    ]
    ui_cmd = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        str(ROOT_DIR / "ui" / "streamlit_app.py"),
        "--server.address",
        UI_HOST,
        "--server.port",
        str(UI_PORT),
        "--server.headless",
        "true",
    ]

    print("Starting IntraSocial REST API...")
    api_proc = subprocess.Popen(api_cmd, cwd=str(ROOT_DIR), env=env)

    health_url = f"http://127.0.0.1:{API_PORT}/api/v1/health"
    if not wait_for_api(health_url):
        print("Error: IntraSocial REST API failed to start within timeout.")
        api_proc.terminate()
        return 1

    print("Starting IntraSocial Streamlit Web UI...")
    ui_proc = subprocess.Popen(ui_cmd, cwd=str(ROOT_DIR), env=env)

    lan_ip = get_lan_ip()
    print("-" * 60)
    print("IntraSocial is running.")
    print(f"Local Web UI : http://127.0.0.1:{UI_PORT}")
    print(f"LAN Web UI   : http://{lan_ip}:{UI_PORT}")
    print(f"REST API Docs: http://{lan_ip}:{API_PORT}/docs")
    print("Press Ctrl+C to stop both services.")
    print("-" * 60)

    def _shutdown(*_: object) -> None:
        for proc in (ui_proc, api_proc):
            if proc.poll() is None:
                proc.terminate()

    signal.signal(signal.SIGINT, _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)

    try:
        while True:
            if api_proc.poll() is not None:
                print("REST API process exited unexpectedly.")
                _shutdown()
                return api_proc.returncode or 1
            if ui_proc.poll() is not None:
                print("Streamlit UI process exited.")
                _shutdown()
                return ui_proc.returncode or 0
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nShutting down IntraSocial...")
        _shutdown()
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
