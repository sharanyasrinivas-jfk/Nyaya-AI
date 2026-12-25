import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import store
from citations import analyse
from privacy import mask
from deadlines import ASSUMPTIONS, explain, status
from engine import ROOT, answer, claude, load_passages


def handle(path, body, token=""):
    if path == "/deadlines":
        dates, warnings = store.calculate(body)
        return {"dates": {k: v.isoformat() for k, v in dates.items()}, "warnings": warnings,
                "explanation": explain(dates), "assumptions": ASSUMPTIONS,
                "status": {k: status(v) for k, v in dates.items()}}
    if path == "/register":
        store.register(body["name"], body["password"])
        return {"ok": True}
    if path == "/login":
        return {"token": store.login(body["name"], body["password"])}
    owner = store.user(token)
    store.run("INSERT INTO audit VALUES(strftime('%s','now'),?,?)", (owner, path))
    if path == "/cases/add":
        store.add_case(owner, body.get("title"), body)
    if path in ("/cases/add", "/cases"):
        return {"cases": store.dashboard(owner)}
    if path == "/feedback":
        store.run("INSERT INTO feedback VALUES(?,?,?,?)",
                  (owner, body["claim"], body["source"], int(bool(body["correct"]))))
        return {"ok": True}
    if path != "/ask":
        raise ValueError("Unknown endpoint")
    llm = (lambda prompt: claude(mask(prompt))) if os.environ.get("ANTHROPIC_API_KEY") else None
    result = answer(body["question"], load_passages(), llm)
    result["passages"] = [{**p, **analyse(p["text"])} for p in result["passages"]]
    return result


class Handler(BaseHTTPRequestHandler):
    def send(self, code, data, kind="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.send(200, (ROOT / "index.html").read_bytes(), "text/html")

    def do_POST(self):
        if self.headers.get("Content-Type") != "application/json":
            return self.send(415, b"{}")
        try:
            size = int(self.headers["Content-Length"])
            if not 0 < size <= 20_000:
                raise ValueError("Request too large or empty")
            body = json.loads(self.rfile.read(size))
            token = self.headers.get("Authorization", "").removeprefix("Bearer ")
            self.send(200, json.dumps(handle(self.path, body, token)).encode())
        except PermissionError as e:
            self.send(401, json.dumps({"error": str(e)}).encode())
        except Exception as e:
            self.send(400, json.dumps({"error": f"{type(e).__name__}: {e}"}).encode())


if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    print("Open http://127.0.0.1:8000")
    ThreadingHTTPServer((host, 8000), Handler).serve_forever()
