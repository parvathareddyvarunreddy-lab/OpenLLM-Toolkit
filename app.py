"""Local single-user WSGI application."""
import json
import os
from pathlib import Path
from threading import BoundedSemaphore

from waitress import serve

import providers

ROOT = Path(__file__).parent
CATALOG = json.loads((ROOT / "models.json").read_text())
MODELS = {m["id"]: m for m in CATALOG["models"]}
FILES = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
         "/style.css": ("style.css", "text/css")}
SLOTS = BoundedSemaphore(2)
HEADERS = [("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff"),
           ("Referrer-Policy", "no-referrer"),
           ("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'; "
            "base-uri 'none'; form-action 'none'; object-src 'none'")]


def application(env, start_response):
    def reply(value, status="200 OK", mime="application/json"):
        body = value if isinstance(value, bytes) else json.dumps(value).encode()
        start_response(status, HEADERS + [("Content-Type", mime + "; charset=utf-8")])
        return [body]

    host = env.get("HTTP_HOST", "")
    if host not in ("127.0.0.1:8765", "localhost:8765"):
        return reply({"error": "Local access only"}, "403 Forbidden")
    path = env["PATH_INFO"]
    method = env["REQUEST_METHOD"]
    if method == "GET" and path in FILES:
        filename, mime = FILES[path]
        return reply((ROOT / "web" / filename).read_bytes(), mime=mime)
    if method == "GET" and path == "/models":
        return reply(dict(CATALOG, enabled=[k for k, m in MODELS.items()
                                            if providers.ready(m["provider"])]))
    if method != "POST" or path != "/run":
        return reply({"error": "Unknown route"}, "404 Not Found")
    if env.get("HTTP_ORIGIN") != "http://" + host or env.get("CONTENT_TYPE") != "application/json":
        return reply({"error": "Use the local toolkit page."}, "403 Forbidden")
    try:
        data = json.loads(env["wsgi.input"].read(65537))
        model = MODELS[data["model"]]
        prompt, demo = data["prompt"], data["demo"]
        if (type(demo) is not bool or not isinstance(prompt, str) or
                not prompt.strip() or len(prompt.encode()) > 16000):
            raise ValueError
    except (TypeError, ValueError, KeyError, RecursionError):
        return reply({"error": "Check model and prompt (16 KB maximum)."}, "400 Bad Request")
    if not demo and not providers.ready(model["provider"]):
        return reply({"error": "Enable this provider first. See README."}, "403 Forbidden")
    if not SLOTS.acquire(blocking=False):
        return reply({"error": "Busy. Try again shortly."}, "429 Too Many Requests")
    try:
        return reply(providers.run(model, prompt, demo))
    except Exception as exc:
        status = exc.args[0] if type(exc) is RuntimeError and exc.args else None
        message = {401: "Check your API key.", 429: "Check quota or rate limits.",
                   404: "Model unavailable. Check model installation or access."}.get(status)
        return reply({"error": message or "Provider failed. Check connectivity and access."},
                     "502 Bad Gateway")
    finally:
        SLOTS.release()


def main():
    print("Open http://127.0.0.1:8765", flush=True)
    serve(application, host="0.0.0.0" if os.getenv("IN_CONTAINER") == "1" else "127.0.0.1",
          port=8765, max_request_body_size=65536, max_request_header_size=8192)


if __name__ == "__main__":
    main()
