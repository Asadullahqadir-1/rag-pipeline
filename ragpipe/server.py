"""python -m ragpipe.server FOLDER   then POST {"question": "..."} to http://localhost:8010/ask"""
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock

from .pipeline import Pipeline


def handler(pipe, lock=Lock()):
    class Handler(BaseHTTPRequestHandler):
        def reply(self, code, body):
            raw = json.dumps(body, ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            self.reply(200, {"chunks": len(pipe.library.index.chunks)}) if self.path == "/health" else self.reply(404, {"error": "not found"})

        def do_POST(self):
            size = int(self.headers.get("Content-Length") or 0)
            if self.path != "/ask" or size > 20_000:
                return self.reply(404 if self.path != "/ask" else 413, {"error": "not found" if self.path != "/ask" else "too long"})
            try:
                question = json.loads(self.rfile.read(size))["question"].strip()
            except (ValueError, KeyError, TypeError, AttributeError):
                question = ""
            if not question:
                return self.reply(400, {"error": 'send {"question": "..."}'})
            with lock:
                pipe.history.clear()
                a = pipe.ask(question)
            self.reply(200, {"answer": a.text, "warnings": a.warnings, "sources": [{"file": c.source, "heading": c.heading, "text": c.text} for c in a.sources]})

        def log_message(self, *a):
            pass
    return Handler


def serve(folder, port=8010):
    pipe = Pipeline()
    pipe.add_folder(folder)
    return ThreadingHTTPServer(("127.0.0.1", port), handler(pipe))


if __name__ == "__main__":
    print("http://localhost:8010")
    serve(sys.argv[1]).serve_forever()
