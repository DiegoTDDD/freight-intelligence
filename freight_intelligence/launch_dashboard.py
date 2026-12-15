"""Start or reuse the loopback dashboard without invoking the data pipeline."""

import argparse
import importlib.util
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


def healthy(port):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/_stcore/health", timeout=1) as response:
            return response.status == 200 and response.read(64).strip() == b"ok"
    except (OSError, urllib.error.URLError):
        return False


def occupied(port):
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=1):
            return True
    except OSError:
        return False


def ensure_dashboard(port=8501, timeout=25):
    if type(port) is not int or not 1024 <= port <= 65535:
        raise ValueError("The port must be between 1024 and 65535")
    url = f"http://127.0.0.1:{port}/"
    if healthy(port):
        return url, False
    if occupied(port):
        raise RuntimeError(f"Port {port} is held by a service that does not answer as the dashboard")
    if importlib.util.find_spec("streamlit") is None:
        raise RuntimeError("Streamlit is not installed in this Python environment; install the project's app extras")
    app = ROOT / "dashboards/app.py"
    if not app.is_file():
        raise RuntimeError("Dashboard file not found; run this from a copy of the repository")
    logs = ROOT / "logs"
    logs.mkdir(exist_ok=True)
    options: dict[str, Any]
    if sys.platform == "win32":
        options = {
            "creationflags": subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
        }
    else:
        options = {"start_new_session": True}
    with (logs / "dashboard.log").open("ab") as log:
        process = subprocess.Popen(
            [sys.executable, "-m", "streamlit", "run", str(app), "--server.address", "127.0.0.1",
             "--server.port", str(port), "--server.headless", "true", "--browser.gatherUsageStats", "false"],
            cwd=ROOT, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, **options,
        )
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if healthy(port):
            return url, True
        if process.poll() is not None:
            raise RuntimeError("The dashboard exited while starting. See logs/dashboard.log")
        time.sleep(0.25)
    # Do not kill a potentially slow startup or any existing user process.
    raise RuntimeError("The dashboard has not answered yet. Check logs/dashboard.log before trying again")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8501)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args(argv)
    try:
        url, started = ensure_dashboard(args.port)
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"Could not open the dashboard: {error}\n")
    print("Dashboard started." if started else "Dashboard was already running.")
    print(url)
    if not args.no_browser:
        webbrowser.open(url)


if __name__ == "__main__":
    main()
