from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from echoes_core.content import load_city_pack, resolve_pack_dir, validate_pack
from echoes_core.progress import ProgressError
from echoes_core.save import load_state, save_state
from echoes_core.session import GameSession

WEB_DIR = Path(__file__).resolve().parent / "web"


def _json(handler: BaseHTTPRequestHandler, status: int, payload: dict):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def _bytes(handler: BaseHTTPRequestHandler, status: int, body: bytes, content_type: str):
    handler.send_response(status)
    handler.send_header("Content-Type", content_type)
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def _location_views(session: GameSession) -> list[dict]:
    locations = []
    for loc in session.locations.values():
        linked = [echo for echo in session.echoes if echo.location_id == loc.id]
        locations.append({
            "id": loc.id,
            "name": loc.name,
            "lat": loc.lat,
            "lng": loc.lng,
            "radius_m": loc.radius_m,
            "district": linked[0].district if linked else "",
            "echo_ids": [echo.id for echo in linked],
        })
    return locations


def build_handler(pack_dir: str | None, save_path: str):
    pack = load_city_pack(resolve_pack_dir(pack_dir))
    errors = validate_pack(pack)
    if errors:
        raise SystemExit("Invalid content: " + "; ".join(errors))
    save = Path(save_path)
    session = GameSession(pack, state=load_state(save))

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):  # quieter
            return

        def _read_json(self) -> dict:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length else b"{}"
            return json.loads(raw.decode("utf-8") or "{}")

        def _serve_static(self, path: str) -> bool:
            if path == "/":
                path = "/index.html"
            allowed = {
                "/index.html": ("index.html", "text/html; charset=utf-8"),
                "/styles.css": ("styles.css", "text/css; charset=utf-8"),
                "/app.js": ("app.js", "application/javascript; charset=utf-8"),
            }
            if path not in allowed:
                return False
            name, ctype = allowed[path]
            file_path = WEB_DIR / name
            if not file_path.exists():
                return False
            _bytes(self, 200, file_path.read_bytes(), ctype)
            return True

        def do_GET(self):
            parsed = urlparse(self.path)
            if self._serve_static(parsed.path):
                return
            if parsed.path == "/api/health":
                return _json(self, 200, {"ok": True})
            if parsed.path == "/api/locations":
                return _json(self, 200, {"locations": _location_views(session)})
            if parsed.path == "/api/state":
                now = datetime.now().astimezone()
                views = []
                for v in session.list_echo_views(now):
                    e = v.echo
                    views.append({
                        "id": e.id,
                        "day_index": e.day_index,
                        "title": e.title,
                        "district": e.district,
                        "status": v.status,
                        "preview": e.preview,
                        "location_id": e.location_id,
                    })
                ending = session.ending_summary()
                return _json(self, 200, {
                    "echoes": views,
                    "locations": _location_views(session),
                    "state": {
                        "tokens": len(session.state.tokens),
                        "completed": len(session.state.completed_echoes),
                        "full_game_unlocked": session.state.full_game_unlocked,
                        "memory_flood_unlocked": session.state.memory_flood_unlocked,
                        "ending": ending.ending_id,
                        "ending_summary": ending.summary,
                    },
                })
            if parsed.path.startswith("/api/echo/"):
                echo_id = parsed.path.rsplit("/", 1)[-1]
                try:
                    echo = session.get_echo(echo_id)
                    loc = session.get_location_for_echo(echo)
                except ProgressError as e:
                    return _json(self, 404, {"error": str(e)})
                return _json(self, 200, {
                    "id": echo.id,
                    "title": echo.title,
                    "preview": echo.preview,
                    "full_memory": echo.full_memory,
                    "standard_memory": echo.standard_memory,
                    "location": {"id": loc.id, "name": loc.name, "lat": loc.lat, "lng": loc.lng, "radius_m": loc.radius_m},
                    "choices": [{"id": c.id, "tone": c.tone.value, "text": c.text} for c in echo.choices],
                    "unlocked_mode": session.state.unlocked_echoes.get(echo.id).value if echo.id in session.state.unlocked_echoes else None,
                    "completed": session.state.has_completed(echo.id),
                })
            return _json(self, 404, {"error": "not found"})

        def do_POST(self):
            parsed = urlparse(self.path)
            try:
                if parsed.path == "/api/unlock/visit":
                    body = self._read_json()
                    echo_id = body["echo_id"]
                    echo = session.get_echo(echo_id)
                    loc = session.get_location_for_echo(echo)
                    if "lat" in body and "lng" in body:
                        lat = float(body["lat"])
                        lng = float(body["lng"])
                        demo = False
                    elif body.get("demo") is True:
                        lat, lng = loc.lat, loc.lng
                        demo = True
                    else:
                        return _json(self, 400, {"error": "lat/lng required unless demo=true"})
                    dist = session.unlock_visit(echo_id, player_lat=lat, player_lng=lng)
                    save_state(session.state, save)
                    return _json(self, 200, {
                        "ok": True,
                        "distance_m": dist,
                        "radius_m": loc.radius_m,
                        "mode": "visit",
                        "demo": demo,
                    })
                if parsed.path == "/api/unlock/deduction":
                    body = self._read_json()
                    echo_id = body["echo_id"]
                    session.unlock_deduction(echo_id)
                    save_state(session.state, save)
                    return _json(self, 200, {"ok": True, "mode": "deduction"})
                if parsed.path == "/api/respond":
                    body = self._read_json()
                    session.respond(body["echo_id"], body["tone"], datetime.now().astimezone())
                    save_state(session.state, save)
                    ending = session.ending_summary()
                    return _json(self, 200, {"ok": True, "ending": ending.ending_id, "tokens": len(session.state.tokens)})
                if parsed.path == "/api/reset":
                    session.state = type(session.state)()
                    save_state(session.state, save)
                    return _json(self, 200, {"ok": True})
                if parsed.path == "/api/debug/unlock-all":
                    session.state.full_game_unlocked = True
                    session.state.memory_flood_unlocked = True
                    save_state(session.state, save)
                    return _json(self, 200, {"ok": True})
            except ProgressError as e:
                return _json(self, 400, {"error": str(e)})
            except Exception as e:
                return _json(self, 400, {"error": str(e)})
            return _json(self, 404, {"error": "not found"})

    return Handler


def run_server(host: str = "127.0.0.1", port: int = 8765, pack_dir: str | None = None, save_path: str = ".local/save.json"):
    handler = build_handler(pack_dir, save_path)
    server = ThreadingHTTPServer((host, port), handler)
    print(f"Echoes local server running at http://{host}:{port}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def main() -> int:
    p = argparse.ArgumentParser(description="Run local Echoes prototype web server")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--pack", default=None, help="City pack directory (defaults to the bundled pilot pack)")
    p.add_argument("--save", default=".local/save.json")
    args = p.parse_args()
    run_server(host=args.host, port=args.port, pack_dir=args.pack, save_path=args.save)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
