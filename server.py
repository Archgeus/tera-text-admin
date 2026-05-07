"""
server.py — Async HTTP server for the TextAdmin web dashboard.

Exposes:
  GET  /              → dashboard HTML
  GET  /api/history   → JSON command history
  POST /api/broadcast → send a QA command and record the result
"""
from __future__ import annotations

import asyncio
import json

from client import COMMAND_LOG, log_command, send_command
from config import ARBITER_HOST, ARBITER_PORT, DASHBOARD_HOST, DASHBOARD_PORT, log
from dashboard import HTML

# ---------------------------------------------------------------------------
# MIME types
# ---------------------------------------------------------------------------

_MIME = {
    "html": "text/html; charset=utf-8",
    "json": "application/json",
}

# ---------------------------------------------------------------------------
# HTTP primitives
# ---------------------------------------------------------------------------

def _http(writer: asyncio.StreamWriter, status: int, body: bytes, mime: str = "application/json") -> None:
    status_text = {
        200: "OK",
        400: "Bad Request",
        404: "Not Found",
        500: "Internal Server Error",
        502: "Bad Gateway",
    }.get(status, "OK")
    resp = (
        f"HTTP/1.1 {status} {status_text}\r\n"
        f"Content-Type: {mime}\r\n"
        f"Content-Length: {len(body)}\r\n"
        "Access-Control-Allow-Origin: *\r\n"
        "Connection: close\r\n\r\n"
    ).encode() + body
    writer.write(resp)


def _json(writer: asyncio.StreamWriter, status: int, data) -> None:
    _http(writer, status, json.dumps(data, ensure_ascii=False).encode(), _MIME["json"])

# ---------------------------------------------------------------------------
# Request handler
# ---------------------------------------------------------------------------

async def _handle(
    reader: asyncio.StreamReader,
    writer: asyncio.StreamWriter,
    arbiter_host: str,
    arbiter_port: int,
) -> None:
    try:
        first = (await asyncio.wait_for(reader.readline(), timeout=5.0)).decode(errors="replace").strip()
        content_length = 0
        while True:
            line = (await asyncio.wait_for(reader.readline(), timeout=2.0)).decode(errors="replace").strip()
            if not line:
                break
            if line.lower().startswith("content-length:"):
                content_length = int(line.split(":", 1)[1].strip())
        body = b""
        if content_length > 0:
            body = await asyncio.wait_for(reader.read(content_length), timeout=5.0)

        parts = first.split()
        if len(parts) < 2:
            _http(writer, 400, b"Bad Request")
            return
        method, path = parts[0], parts[1].split("?")[0]

        if method == "GET" and path in ("/", "/index.html"):
            _http(writer, 200, HTML.encode(), _MIME["html"])

        elif method == "GET" and path == "/api/history":
            _json(writer, 200, {
                "arbiter": f"{arbiter_host}:{arbiter_port}",
                "history": list(COMMAND_LOG),
            })

        elif method == "POST" and path == "/api/broadcast":
            try:
                data = json.loads(body)
                msg = str(data.get("message", "")).strip()
                if not msg:
                    _json(writer, 400, {"error": "message is required"})
                    return
                ok, reply = await send_command(msg, arbiter_host, arbiter_port)
                log_command(msg, ok, reply)
                if ok:
                    _json(writer, 200, {"message": "Command accepted", "reply": reply})
                else:
                    _json(writer, 502, {"error": reply})
            except json.JSONDecodeError:
                _json(writer, 400, {"error": "invalid JSON"})
            except Exception as e:
                _json(writer, 500, {"error": str(e)})

        else:
            _json(writer, 404, {"error": "not found"})

    except Exception:
        pass
    finally:
        try:
            await writer.drain()
            writer.close()
        except Exception:
            pass

# ---------------------------------------------------------------------------
# Server entry point
# ---------------------------------------------------------------------------

async def serve(
    dashboard_host: str = DASHBOARD_HOST,
    dashboard_port: int = DASHBOARD_PORT,
    arbiter_host: str = ARBITER_HOST,
    arbiter_port: int = ARBITER_PORT,
) -> None:
    def handler(r, w):
        return asyncio.ensure_future(_handle(r, w, arbiter_host, arbiter_port))

    server = await asyncio.start_server(handler, dashboard_host, dashboard_port)
    log.info(f"TextAdmin dashboard → http://{dashboard_host}:{dashboard_port}/")
    log.info(f"Arbiter TextAdmin target → {arbiter_host}:{arbiter_port}")
    async with server:
        await server.serve_forever()
