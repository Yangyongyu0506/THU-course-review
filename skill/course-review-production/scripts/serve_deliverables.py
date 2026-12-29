#!/usr/bin/env python3
"""Serve the deliverables directory locally with HTTP Range support.

DSH's sidebar HTML preview runs in a sandbox: it removes links and cannot load
sibling media/PDF files.  Opening the bundle through this small HTTP server in
a normal browser avoids that restriction.

Usage:
    python3 scripts/serve_deliverables.py                # http://127.0.0.1:8765/
    python3 scripts/serve_deliverables.py --port 9000
    python3 scripts/serve_deliverables.py --bind 0.0.0.0 # only if LAN access needed
"""
from __future__ import annotations

import argparse
import os
import posixpath
import re
import shutil
import sys
import urllib.parse
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DIR = ROOT / "deliverables"
RANGE_RE = re.compile(r"^bytes=(\d*)-(\d*)$")


class RangeHandler(SimpleHTTPRequestHandler):
    """SimpleHTTPRequestHandler + one-range byte serving for video seeking."""

    protocol_version = "HTTP/1.1"
    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".srt": "application/x-subrip; charset=utf-8",
        ".md": "text/markdown; charset=utf-8",
        ".mp4": "video/mp4",
        ".jpg": "image/jpeg",
        ".png": "image/png",
        ".pdf": "application/pdf",
    }

    def send_head(self):
        # A prior HEAD request may have set range state; reset it per request.
        self._range_bytes_left = None
        # Let the stock handler serve directory index pages and headers.
        path = self.translate_path(self.path)
        if os.path.isdir(path):
            return super().send_head()

        range_header = self.headers.get("Range")
        if not range_header:
            return super().send_head()

        try:
            f = open(path, "rb")
        except OSError:
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return None

        try:
            fs = os.fstat(f.fileno())
            size = fs.st_size
            match = RANGE_RE.match(range_header.strip())
            if not match:
                self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                self.send_header("Content-Range", f"bytes */{size}")
                self.end_headers()
                f.close()
                return None
            start_s, end_s = match.groups()
            if start_s == "":
                if end_s == "":
                    raise ValueError("empty range")
                length = int(end_s)
                start = max(size - length, 0)
                end = size - 1
            else:
                start = int(start_s)
                end = int(end_s) if end_s else size - 1
            if start > end or start >= size or end < 0:
                self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                self.send_header("Content-Range", f"bytes */{size}")
                self.end_headers()
                f.close()
                return None
            end = min(end, size - 1)
            length = end - start + 1
            f.seek(start)

            self.send_response(HTTPStatus.PARTIAL_CONTENT)
            self.send_header("Content-Type", self.guess_type(path))
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            self.send_header("Content-Length", str(length))
            self.end_headers()
            self._range_bytes_left = length
            return f
        except Exception:
            f.close()
            raise

    def copyfile(self, source, outputfile):
        left = getattr(self, "_range_bytes_left", None)
        if left is None:
            return super().copyfile(source, outputfile)
        self._range_bytes_left = None
        # Shutil copies exactly the requested number of bytes for a 206 body.
        remaining = left
        while remaining > 0:
            chunk = source.read(min(1024 * 512, remaining))
            if not chunk:
                break
            outputfile.write(chunk)
            remaining -= len(chunk)

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bind", default="127.0.0.1", help="bind address (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8765, help="TCP port (default: 8765)")
    parser.add_argument("--directory", default=str(DEFAULT_DIR), help="directory to serve")
    args = parser.parse_args()
    directory = Path(args.directory).resolve()
    if not (directory / "index.html").exists():
        raise SystemExit(f"index.html was not found in {directory}")

    handler = lambda *a, **kw: RangeHandler(*a, directory=str(directory), **kw)
    httpd = ThreadingHTTPServer((args.bind, args.port), handler)
    host = "127.0.0.1" if args.bind in ("0.0.0.0", "::") else args.bind
    print(f"Serving {directory}", file=sys.stderr, flush=True)
    print(f"Open http://{host}:{args.port}/ in a browser", file=sys.stderr, flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
