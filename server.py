#!/usr/bin/env python3
"""
Local web server for the Clean Slate letter generator.

Serves the liquid-glass UI and bridges the browser to the local Ollama model,
reusing the prompt-building logic from generate.py. Standard library only.

Run:  python server.py        (then open the localhost URL it prints)
Or just double-click run.bat.
"""

import json
import os
import re
import smtplib
import sys
import threading
import webbrowser
import urllib.request
import urllib.error
from email.message import EmailMessage
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import generate as G  # reuse prompt logic + ollama_chat
import import_state_officials as IMPORTER

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(HERE, "web")
PORT = int(os.environ.get("PORT", "8842"))
PLACEHOLDER_RE = re.compile(r"\[[^\]]+\]")

CT = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".svg": "image/svg+xml",
    ".ico": "image/x-icon",
}


def list_models():
    try:
        with urllib.request.urlopen(G.OLLAMA_URL + "/api/tags", timeout=10) as r:
            data = json.loads(r.read().decode("utf-8"))
        names = [m["name"] for m in data.get("models", [])]
        return names
    except Exception:
        return []


def load_dotenv():
    path = os.path.join(HERE, ".env")
    if not os.path.isfile(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value


def mail_configured():
    return all(os.environ.get(k) for k in ("SMTP_HOST", "SMTP_PORT", "SMTP_USER", "SMTP_PASS", "MAIL_FROM"))


def mail_public_config():
    return {
        "host": os.environ.get("SMTP_HOST", ""),
        "port": os.environ.get("SMTP_PORT", "587"),
        "user": os.environ.get("SMTP_USER", ""),
        "from": os.environ.get("MAIL_FROM", ""),
        "reply_to": os.environ.get("MAIL_REPLY_TO", ""),
        "ssl": os.environ.get("SMTP_SSL", "").lower() in ("1", "true", "yes"),
    }


def save_mail_config(body):
    values = {
        "SMTP_HOST": body.get("host", "").strip(),
        "SMTP_PORT": str(body.get("port", "587")).strip(),
        "SMTP_USER": body.get("user", "").strip(),
        "SMTP_PASS": body.get("pass", "").strip(),
        "SMTP_SSL": "true" if body.get("ssl") else "false",
        "MAIL_FROM": body.get("from", "").strip(),
        "MAIL_REPLY_TO": body.get("reply_to", "").strip(),
    }
    lines = [
        "# Local email sending. This file is ignored by git.",
        *[f"{key}={value}" for key, value in values.items()],
        "",
    ]
    with open(os.path.join(HERE, ".env"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    for key, value in values.items():
        os.environ[key] = value


def send_mail(to_addr, subject, content):
    if not mail_configured():
        raise RuntimeError("Email is not configured. Add SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS, and MAIL_FROM to local .env.")
    msg = EmailMessage()
    msg["From"] = os.environ["MAIL_FROM"]
    msg["To"] = to_addr
    msg["Subject"] = subject
    reply_to = os.environ.get("MAIL_REPLY_TO")
    if reply_to:
        msg["Reply-To"] = reply_to
    msg.set_content(content)
    host = os.environ["SMTP_HOST"]
    port = int(os.environ["SMTP_PORT"])
    use_ssl = os.environ.get("SMTP_SSL", "").lower() in ("1", "true", "yes")
    if use_ssl:
        with smtplib.SMTP_SSL(host, port, timeout=30) as smtp:
            smtp.login(os.environ["SMTP_USER"], os.environ["SMTP_PASS"])
            smtp.send_message(msg)
    else:
        with smtplib.SMTP(host, port, timeout=30) as smtp:
            smtp.ehlo()
            smtp.starttls()
            smtp.login(os.environ["SMTP_USER"], os.environ["SMTP_PASS"])
            smtp.send_message(msg)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):  # quiet
        pass

    def _send(self, code, body, ctype="application/json"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body).encode("utf-8")
        elif isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        n = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(n).decode("utf-8")) if n else {}

    # ---- GET ----
    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/":
            return self._serve_file("index.html")
        if path == "/api/data":
            angles = G.load("angles.json")
            return self._send(200, {
                "officials": G.load("officials.json"),
                "types": [key for key in angles.keys() if not key.startswith("_")],
                "models": list_models(),
                "default_model": G.DEFAULT_MODEL,
                "ollama": G.OLLAMA_URL,
                "mail_configured": mail_configured(),
                "mail": mail_public_config(),
                "states": [{"abbr": k, "name": v} for k, v in IMPORTER.STATE_NAMES.items() if k != "dc"],
            })
        if path.startswith("/web/"):
            return self._serve_file(path[len("/web/"):])
        return self._send(404, {"error": "not found"})

    def _serve_file(self, rel):
        safe = os.path.normpath(rel).replace("\\", "/")
        if safe.startswith(".."):
            return self._send(403, {"error": "forbidden"})
        full = os.path.join(WEB, safe)
        if not os.path.isfile(full):
            return self._send(404, {"error": "not found"})
        ext = os.path.splitext(full)[1]
        with open(full, "rb") as f:
            data = f.read()
        self.send_response(200)
        self.send_header("Content-Type", CT.get(ext, "application/octet-stream"))
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    # ---- POST ----
    def do_POST(self):
        path = self.path.split("?")[0]
        try:
            body = self._read_json()
        except Exception as e:
            return self._send(400, {"error": f"bad json: {e}"})

        if path == "/api/generate":
            return self._generate(body)
        if path == "/api/email":
            return self._email(body)
        if path == "/api/mail-config":
            return self._mail_config(body)
        if path == "/api/import-state":
            return self._import_state(body)
        if path == "/api/save":
            return self._save(body)
        if path == "/api/officials":
            return self._save_officials(body)
        return self._send(404, {"error": "not found"})

    def _generate(self, body):
        official = body.get("official")
        if not official:
            return self._send(400, {"error": "missing official"})
        text = " ".join(str(official.get(field, "")) for field in ("salutation", "name", "title", "notes"))
        if PLACEHOLDER_RE.search(text) and not body.get("allow_placeholders"):
            return self._send(400, {
                "error": "This recipient still has [bracketed] placeholders. Replace them before generating."
            })
        model = body.get("model") or G.DEFAULT_MODEL
        temp = float(body.get("temperature", 0.8))
        avoid = body.get("avoid", [])
        profile = G.load("profile.json")
        angles = G.load("angles.json")
        angle = angles.get(official.get("type"), angles["default"])
        system = G.build_system(profile)
        user = G.build_user(official, angle, profile, avoid)
        try:
            letter = G.ollama_chat(model, system, user, temp)
        except SystemExit as e:
            return self._send(502, {"error": str(e)})
        except Exception as e:
            return self._send(502, {"error": f"ollama: {e}"})
        return self._send(200, {
            "letter": letter,
            "hook": G.first_line_hook(letter),
            "style_warnings": G.style_issues(letter),
        })

    def _save(self, body):
        oid = G.slug(body.get("id", "letter"))
        content = body.get("content", "")
        outdir = os.path.join(HERE, "output")
        os.makedirs(outdir, exist_ok=True)
        path = os.path.join(outdir, f"{oid}.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write(content.rstrip() + "\n")
        return self._send(200, {"saved": path})

    def _email(self, body):
        official = body.get("official") or {}
        to_addr = (body.get("to") or official.get("email") or "").strip()
        content = (body.get("content") or "").strip()
        subject = (body.get("subject") or f"Clean Slate letter for {official.get('name', 'your office')}").strip()
        if not to_addr:
            return self._send(400, {"error": "recipient has no email address"})
        if PLACEHOLDER_RE.search(to_addr):
            return self._send(400, {"error": "recipient email still has a placeholder"})
        if not content:
            return self._send(400, {"error": "letter content is empty"})
        try:
            send_mail(to_addr, subject, content)
        except Exception as e:
            return self._send(502, {"error": str(e)})
        return self._send(200, {"sent": True, "to": to_addr})

    def _mail_config(self, body):
        save_mail_config(body)
        return self._send(200, {"saved": True, "mail_configured": mail_configured(), "mail": mail_public_config()})

    def _import_state(self, body):
        abbr = (body.get("state") or "").lower().strip()
        mode = body.get("mode") or "replace-state"
        if abbr not in IMPORTER.STATE_NAMES:
            return self._send(400, {"error": "choose a valid state"})
        if mode not in ("append", "replace-state", "replace-all"):
            return self._send(400, {"error": "bad import mode"})
        path = os.path.join(HERE, "officials.json")
        state_name = IMPORTER.STATE_NAMES[abbr]
        try:
            text = IMPORTER.fetch_csv(abbr)
            import csv
            rows = list(csv.DictReader(text.splitlines()))
            imported = [IMPORTER.row_to_official(row, abbr, state_name) for row in rows if row.get("name")]
            gov = IMPORTER.governor_official(abbr, state_name)
            if gov:
                imported.insert(0, gov)
            existing = [] if mode == "replace-all" else IMPORTER.load_json(path, [])
            if mode == "replace-state":
                existing = [o for o in existing if (o.get("state") or "").lower() != state_name.lower()]
            by_id = {o["id"]: o for o in existing if o.get("id")}
            for official in imported:
                by_id[official["id"]] = official
            out = list(by_id.values())
            with open(path, "w", encoding="utf-8") as f:
                json.dump(out, f, indent=2, ensure_ascii=False)
        except Exception as e:
            return self._send(502, {"error": str(e)})
        return self._send(200, {"imported": len(imported), "state": state_name, "officials": out})

    def _save_officials(self, body):
        officials = body.get("officials")
        if not isinstance(officials, list):
            return self._send(400, {"error": "officials must be a list"})
        with open(os.path.join(HERE, "officials.json"), "w", encoding="utf-8") as f:
            json.dump(officials, f, indent=2)
        return self._send(200, {"saved": True, "count": len(officials)})


def main():
    os.chdir(HERE)
    load_dotenv()
    port = PORT
    srv = None
    for cand in [PORT, PORT + 1, PORT + 2, PORT + 3, 0]:
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", cand), Handler)
            port = srv.server_address[1]
            break
        except OSError as e:
            print(f"  Port {cand} unavailable ({e}); trying next…")
    if srv is None:
        sys.exit("  Could not bind any port.")
    url = f"http://localhost:{port}"
    print(f"\n  Clean Slate Letters  ->  {url}")
    print(f"  Ollama: {G.OLLAMA_URL}")
    models = list_models()
    print(f"  Models found: {len(models)}" + (f" (e.g. {models[0]})" if models else " -- is Ollama running?"))
    print("  Ctrl+C to stop.\n")
    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n  Stopped.")


if __name__ == "__main__":
    main()
