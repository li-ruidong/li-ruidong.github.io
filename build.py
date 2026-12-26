"""Generate the public HTML. Run from any directory with Python 3.10+."""
import argparse
from html.parser import HTMLParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import mimetypes
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit

sys.dont_write_bytecode = True
from _sitegen.common import require
from _sitegen.layout import ROOT, read_data, render


class Document(HTMLParser):
    def __init__(self, path, html):
        super().__init__()
        self.path = path
        self.ids = set()
        self.urls = []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        if "id" in attrs:
            key = attrs["id"]
            require(key and key not in self.ids, f"{self.path}: duplicate or empty id {key!r}")
            self.ids.add(key)
        for key in ("src", "href", "data-motion"):
            if key in attrs:
                self.urls.append(attrs[key])
        if tag == "source" and attrs.get("srcset"):
            self.urls.extend(candidate.split()[0] for candidate in attrs["srcset"].split(","))


def asset_file(path):
    require(path.startswith("/assets/") and "\\" not in path and ".." not in path.split("/"),
            f"Invalid asset path {path}")
    file = ROOT / path[1:]
    require(file.resolve().is_relative_to((ROOT / "assets").resolve()) and file.is_file(),
            f"Missing asset: {path}")
    # Linux file names are case sensitive even when developing on Windows.
    for parent in file.parents:
        if parent == ROOT:
            break
        require(file.name in {p.name for p in parent.iterdir()}, f"Check asset letter case: {path}")
        file = parent
    return ROOT / path[1:]


def validate(output):
    docs = {"/" + path.removesuffix("index.html"): Document(path, html)
            for path, html in output.items()}
    for page, doc in docs.items():
        for value in doc.urls:
            target = urlsplit(value)
            if target.scheme in ("mailto", "https", "http"):
                continue
            dest = unquote(target.path) or page
            if dest.startswith("/assets/"):
                asset_file(dest)
                continue
            require(dest in docs, f"{page}: unknown page {dest}")
            if target.fragment:
                anchor = unquote(target.fragment)
                require(anchor in docs[dest].ids, f"{page}: missing link target {value}")


def update(output, check=False):
    """Validate all inputs before writing. Replace each changed file atomically."""
    changes = []
    for name, html in output.items():
        file = ROOT / name
        if not file.is_file() or file.read_text(encoding="utf-8") != html:
            changes.append(name)
    if check:
        require(not changes, "Outdated HTML, run python build.py: " + ", ".join(changes))
    elif changes:
        with TemporaryDirectory(dir=ROOT, prefix=".site-build-") as folder:
            for name in changes:
                temp = Path(folder) / name
                temp.parent.mkdir(parents=True, exist_ok=True)
                temp.write_bytes(output[name].encode("utf-8"))
            for name in changes:
                (ROOT / name).parent.mkdir(parents=True, exist_ok=True)
                (Path(folder) / name).replace(ROOT / name)
                print("Updated:", name)
    print(f"OK: {len(output)} pages checked, {len(changes)} changed.")


def preview(output, port):
    """Only serve the rendered pages and public assets, never the repository root."""
    public = {"/" + p.removesuffix("index.html"): html.encode("utf-8") for p, html in output.items()}
    public["/resources/dem4geo/"] = (ROOT / "resources/dem4geo/index.html").read_bytes()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            path = unquote(urlsplit(self.path).path)
            if path.endswith("/index.html"):
                path = path.removesuffix("index.html")
            if path in public:
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(public[path])))
                self.end_headers()
                self.wfile.write(public[path])
            else:
                try:
                    file = asset_file(path)
                except (ValueError, OSError):
                    self.send_error(404)
                    return
                self.send_response(200)
                self.send_header("Content-Type", mimetypes.guess_type(file.name)[0] or "application/octet-stream")
                self.send_header("Content-Length", str(file.stat().st_size))
                self.end_headers()
                with file.open("rb") as src:
                    shutil.copyfileobj(src, self.wfile)

    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as httpd:
        print(f"Preview http://127.0.0.1:{httpd.server_port}/   Ctrl+C to stop.", flush=True)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--check", action="store_true", help="Verify committed HTML without writing files")
    modes.add_argument("--preview", action="store_true", help="Preview from data without writing HTML")
    parser.add_argument("--port", type=int, default=8000, help="Preview port (default 8000)")
    args = parser.parse_args()
    output = render(read_data(ROOT / "_content"))
    validate(output)
    if args.preview:
        preview(output, args.port)
    else:
        update(output, args.check)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError, AttributeError, IndexError) as error:
        sys.exit(f"Build failed: {error}")
