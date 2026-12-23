"""Capture only synthetic data on a temporary loopback server. Run from the project root."""
import os
from pathlib import Path
import socket
from tempfile import TemporaryDirectory
from threading import Thread
import time
import sys
import json

from playwright.sync_api import sync_playwright
import uvicorn


def main():
    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root))
    os.environ.pop("OPENAI_API_KEY", None)
    with TemporaryDirectory() as temp, socket.socket() as sock:
        os.environ["HIRENOVA_DB"] = str(Path(temp) / "demo.db")
        from app.main import app
        sock.bind(("127.0.0.1", 0))
        url = f"http://127.0.0.1:{sock.getsockname()[1]}"
        server = uvicorn.Server(uvicorn.Config(app, log_level="error"))
        thread = Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        try:
            for _ in range(100):
                if server.started:
                    break
                time.sleep(0.05)
            if not server.started:
                raise RuntimeError("Demo server failed to start")
            with sync_playwright() as p:
                browser = p.chromium.launch()
                page = browser.new_page(viewport={"width": 1150, "height": 820})
                page.goto(url)
                page.fill("#title", "Python Backend Developer")
                page.fill("#description", "Build REST APIs with Python and FastAPI. Store job records in PostgreSQL and write tests with pytest.")
                page.click("#job-form button")
                page.get_by_text("Job saved.", exact=False).wait_for()
                page.fill("#skills", "Python, FastAPI, REST APIs, pytest")
                page.click("#run")
                page.wait_for_selector("#result")
                result = json.loads(page.inner_text("#result"))
                assert result["coverage_percent"] == 80 and not result["model_used"]
                page.screenshot(path=str(root / "docs" / "workflow.png"), full_page=True)
                browser.close()
        finally:
            server.should_exit = True
            thread.join(timeout=5)


if __name__ == "__main__":
    main()
