#!/usr/bin/env python3
"""Christmas list server: serves index.html and saves ideas to data.json.

Run:  python3 server.py   then open http://localhost:1225
"""
import json
import os
import threading
import uuid
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

PORT = 1225  # 12/25
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data.json")
NAMES = ["Gloria", "Marty", "Max", "Charlie", "Chelsea", "Caia", "Maquade",
         "Matt", "Brandon", "JJ", "Morgan", "Patricia", "Johnny", "Silvana", "Tyler"]
STATUSES = ("idea", "bought", "wrapped")
EDITABLE = ("text", "status", "link", "image", "notes")
lock = threading.Lock()


def load():
    if os.path.exists(DATA):
        with open(DATA) as f:
            data = json.load(f)
    else:
        data = {"people": [{"id": n.lower(), "name": n, "ideas": []} for n in NAMES]}
    data.setdefault("stocking", {"id": "stocking", "name": "Stocking stuffers", "ideas": []})
    return data


def lists(data):
    """Every list that holds ideas: each person, plus the shared stocking-stuffer list."""
    return data["people"] + [data["stocking"]]


def save(data):
    tmp = DATA + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, indent=2)
    os.replace(tmp, DATA)  # swap in whole file so a crash can't leave it half-written


def find_idea(data, idea_id):
    for p in lists(data):
        for i in p["ideas"]:
            if i["id"] == idea_id:
                return p, i
    return None, None


def apply(data, op):
    kind = op.get("op")
    if kind == "add":
        person = next((p for p in lists(data) if p["id"] == op.get("person")), None)
        text = (op.get("text") or "").strip()
        if not person or not text:
            raise ValueError("add needs a list and some text")
        person["ideas"].append({"id": uuid.uuid4().hex[:10], "text": text[:300],
                                "status": "idea", "link": "", "image": "", "notes": "",
                                "added": datetime.now().isoformat(timespec="seconds")})
    elif kind == "update":
        _, idea = find_idea(data, op.get("idea"))
        if not idea:
            raise ValueError("that idea no longer exists")
        for k, v in (op.get("fields") or {}).items():
            if k == "price":  # estimated dollars; null clears it
                if v is None or (isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v < 100000):
                    idea["price"] = None if v is None else round(float(v), 2)
                continue
            if k not in EDITABLE or not isinstance(v, str):
                continue
            if k == "status" and v not in STATUSES:
                continue
            idea[k] = v.strip()[:2000]
    elif kind == "person":  # per-person settings, e.g. {"getsStocking": true}
        person = next((p for p in data["people"] if p["id"] == op.get("person")), None)
        if not person:
            raise ValueError("that person doesn't exist")
        v = (op.get("fields") or {}).get("getsStocking")
        if isinstance(v, bool):
            person["getsStocking"] = v
    elif kind == "delete":
        person, idea = find_idea(data, op.get("idea"))
        if idea:
            person["ideas"].remove(idea)
    else:
        raise ValueError("unknown op")


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=os.path.join(HERE, "public"), **kw)

    def send_json(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/data":
            with lock:
                return self.send_json(200, load())
        return super().do_GET()

    def do_POST(self):
        if self.path != "/api/op":
            return self.send_json(404, {"error": "not found"})
        try:
            op = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            with lock:
                data = load()
                apply(data, op)
                save(data)
            return self.send_json(200, data)
        except (ValueError, json.JSONDecodeError) as e:
            return self.send_json(400, {"error": str(e)})

    def log_message(self, fmt, *args):
        if "/api/data" not in (args[0] if args else ""):
            super().log_message(fmt, *args)


if __name__ == "__main__":
    with lock:
        if not os.path.exists(DATA):
            save(load())
    print(f"Christmas list running at http://localhost:{PORT}")
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
