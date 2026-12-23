"""Serve the static source checkout for local preview."""

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit


# Public routes that Apache rewrites to an HTML file.
ROUTES = {"/archive", "/neon-grind", "/reel", "/clients/audits/sported"}


class PreviewHandler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        route = urlsplit(path).path.rstrip("/")
        if route in ROUTES:
            path = f"{route}.html"
        return super().translate_path(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    handler = partial(PreviewHandler, directory=str(root))
    with ThreadingHTTPServer(("127.0.0.1", args.port), handler) as server:
        print(f"Previewing {root} at http://localhost:{server.server_port}/", flush=True)
        server.serve_forever()
