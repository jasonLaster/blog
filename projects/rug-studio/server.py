#!/usr/bin/env python3
"""Serve the offline copy of Rug Studio and render a fixed scene in Blender."""
import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "rug-studio" / "dist"
ENGINE = ROOT / "engine"
BLENDER = Path("/Applications/Blender.app/Contents/MacOS/Blender")
RUGS = frozenset(json.loads((ENGINE / "rugs.json").read_text()))
LIGHTS = ("sunny", "overcast", "evening")
ASSET_TYPES = {".js": "text/javascript", ".woff2": "font/woff2", ".bin": "application/octet-stream",
               ".webp": "image/webp", ".svg": "image/svg+xml", ".jpg": "image/jpeg",
               ".html": "text/html", ".css": "text/css", ".json": "application/json", ".txt": "text/plain"}
# The only web-readable files are the same ones that ship in the private static site.
FILES = {"/" + p.relative_to(ASSETS).as_posix(): p for p in ASSETS.rglob("*")
         if p.is_file() and not p.is_symlink() and p.suffix in ASSET_TYPES
         and all(not x.startswith(".") for x in p.relative_to(ASSETS).parts)
         and ASSETS in p.resolve().parents}
FILES["/"] = FILES["/index.html"]


def checked_job(data):
    """No user-supplied paths, lights, materials, Blender options, or scene scripts."""
    def number(v, a, b):
        if type(v) not in (float, int) or not a <= v <= b:
            raise ValueError("Camera coordinate out of range")
        return v

    def point(v, a, b):
        if type(v) is not list or len(v) != 3:
            raise ValueError("Expected a 3D point")
        return [number(x, a, b) for x in v]

    def dot(a, b):
        return sum(x*y for x, y in zip(a, b))

    if set(data) != {"rug", "light", "camera"} or data["rug"] not in RUGS or data["light"] not in LIGHTS:
        raise ValueError("Unknown selection")
    c = data["camera"]
    if set(c) != {"eye", "forward", "right", "up", "t", "aspect", "u", "v", "plan"} or type(c["plan"]) is not bool:
        raise ValueError("Invalid camera")
    xyz = point(c["eye"], -3.5, 7)
    number(xyz[0], .25, 3.65)
    number(xyz[1], -1., 7.0)
    number(xyz[2], 1.04, 2.48)
    f, r, v = [point(c[k], -1.00001, 1.00001) for k in ("forward", "right", "up")]
    for a, b in ((f, r), (r, v), (v, f)):
        if abs(dot(a, a)-1.) > 1e-4 or abs(dot(a, b)) > 1e-4:
            raise ValueError("Invalid rotation")
    if dot(f, [r[1]*v[2]-r[2]*v[1], r[2]*v[0]-r[0]*v[2], r[0]*v[1]-r[1]*v[0]]) > -.999:
        raise ValueError("Invalid camera frame")
    aspect = number(c["aspect"], .15, 9.)
    number(c["t"], .08, 22 if c["plan"] else 2.3)
    number(c["u"], -4, 4)
    number(c["v"], -4, 4)
    return dict(camera=c, rug=data["rug"], light=data["light"],
                width=round(1800 * min(1, aspect)), samples=96)


def render(server, job):
    with tempfile.TemporaryDirectory(prefix="rug-studio-") as tmp:
        request = Path(tmp) / "camera.json"
        output = Path(tmp) / "room.jpg"
        request.write_text(json.dumps(job, allow_nan=False))
        cmd = [str(BLENDER), "-b", "--factory-startup", "--disable-autoexec",
               "--python-exit-code", "1", "-P", str(ENGINE / "live_render.py"),
               "--", str(request), str(output)]
        # No shell. The job is parsed as plain data by the bundled render script.
        with subprocess.Popen(cmd, cwd=tmp, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}) as proc:
            server.child = proc
            try:
                try:
                    output_log = proc.communicate(timeout=1200)[0]
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.communicate()
                    raise
                if proc.returncode or not output.exists():
                    print(output_log[-4096:].decode(errors="replace"), file=sys.stderr, flush=True)
                    raise RuntimeError("Blender failed")
            finally:
                server.child = None
        result = output.read_bytes()
        if not (result.startswith(b"\xff\xd8") and result.endswith(b"\xff\xd9")):
            raise RuntimeError("Incomplete render")
        return result


class Handler(BaseHTTPRequestHandler):
    server_version = "RugStudio"
    sys_version = ""
    timeout = 15

    def log_message(self, *args):
        pass

    def respond(self, code, body=b"", mime="text/plain", cache=False):
        self.send_response(code)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "private, max-age=86400" if cache else "no-store")
        self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' blob:; "
                         "style-src 'self' 'unsafe-inline'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        if self.command != "HEAD" and body:
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

    def allowed(self):
        origin = self.server.origin
        return (self.headers.get("Host") == origin[7:] and self.headers.get("Origin", origin) == origin
                and self.headers.get("Sec-Fetch-Site", "none") in ("none", "same-origin")
                and self.path.startswith("/") and not self.path.startswith("//"))

    def do_GET(self):
        if not self.allowed():
            return self.respond(403)
        path = unquote(self.path.partition("?")[0])
        self.server.last_seen = time.monotonic()
        if path == "/api/status":
            return self.respond(200, json.dumps({"cycles": os.access(BLENDER, os.X_OK)}).encode(), "application/json")
        file = FILES.get(path)
        if not file:
            return self.respond(404)
        self.respond(200, file.read_bytes(), ASSET_TYPES[file.suffix],
                     file.suffix in (".webp", ".jpg", ".woff2", ".bin"))

    do_HEAD = do_GET

    def do_POST(self):
        if (not self.allowed() or self.path != "/api/render" or self.headers.get("Origin") != self.server.origin
                or self.headers.get("X-Rug-Studio") != "cycles"
                or self.headers.get_content_type() != "application/json"):
            return self.respond(403)
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 1 <= size <= 4096:
                return self.respond(413)
            job = checked_job(json.loads(self.rfile.read(size)))
        except (ValueError, TypeError, KeyError, OverflowError, RecursionError):
            return self.respond(400, b"Invalid scene or camera")
        if not os.access(BLENDER, os.X_OK):
            return self.respond(503, b"Blender is missing")
        if not self.server.gate.acquire(blocking=False):
            return self.respond(429, b"A render is already running")
        try:
            self.respond(200, render(self.server, job), "image/jpeg")
        except (RuntimeError, OSError, subprocess.SubprocessError) as e:
            print("Render failed", e, file=sys.stderr, flush=True)
            self.respond(500, b"Could not render view")
        finally:
            self.server.last_seen = time.monotonic()
            self.server.gate.release()


class StudioServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, port=0):
        super().__init__(("127.0.0.1", port), Handler)
        self.origin = "http://127.0.0.1:%d" % self.server_port
        self.last_seen = time.monotonic()
        self.child = None
        self.gate = threading.Lock()
        self.timeout = 1
        self.stop = False

    def request_stop(self, *_):
        self.stop = True
        if self.child is not None and self.child.poll() is None:
            self.child.terminate()


def main():
    args = argparse.ArgumentParser(description="Use the 3D viewer and Blender on this Mac.")
    args.add_argument("--no-open", action="store_true", help="Print the address without opening the browser")
    args.add_argument("--port", type=int, default=0, help="Choose a local port, by default an unused one")
    opts = args.parse_args()
    with StudioServer(opts.port) as server:
        signal.signal(signal.SIGINT, server.request_stop)
        signal.signal(signal.SIGTERM, server.request_stop)
        url = server.origin + "/"
        print(url, flush=True)
        if not opts.no_open:
            subprocess.run(["/usr/bin/open", url], check=False)
        while not server.stop and (server.gate.locked() or time.monotonic() - server.last_seen < 3600):
            server.handle_request()
        if server.stop and server.gate.acquire(timeout=4):
            server.gate.release()
        elif server.child is not None:
            server.child.kill()


if __name__ == "__main__":
    main()
