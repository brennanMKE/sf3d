"""Draws preview.png, the README picture: make preview

Needs Chrome or Chromium. GitHub runs this after every merge and puts the result on the `preview` branch, so nobody
has to commit it.
"""
import shutil
import subprocess
import sys
import tempfile
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BROWSERS = ["google-chrome", "chromium", "chromium-browser", "chrome",
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Chromium.app/Contents/MacOS/Chromium"]


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    view = sys.argv[1] if len(sys.argv) > 1 else ""          # yaw,pitch,distance,x,z to try another angle
    out = Path(sys.argv[2] if len(sys.argv) > 2 else ROOT / "preview.png").resolve()
    if not (ROOT / "site" / "model.js").exists():
        sys.exit("Run make first")
    browser = next(filter(None, map(shutil.which, BROWSERS)), None)
    if not browser:
        sys.exit("Install Chrome or Chromium to draw the preview")
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=ROOT / "site"))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    out.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        command = [browser, "--headless=new", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-first-run",
                   f"--user-data-dir={profile}", "--window-size=1200,860", "--hide-scrollbars",
                   "--virtual-time-budget=6000", f"--screenshot={out}",
                   f"http://127.0.0.1:{server.server_port}/?preview={view}"]
        try:
            subprocess.run(command, timeout=90, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            pass                                             # some versions draw the picture, then don't quit
    if not out.exists() or out.stat().st_size < 50_000:      # an empty scene compresses to almost nothing
        sys.exit("The preview came out empty")
    print(f"{out.name}: {out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
