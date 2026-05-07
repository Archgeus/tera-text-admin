"""
client.py — Core TextAdmin TCP client.

Handles the UTF-16LE wire protocol to ArbiterServer port 8082 and keeps
an in-memory command history for the current process.
"""
from __future__ import annotations

import asyncio
import collections
import time

from config import ARBITER_HOST, ARBITER_PORT, log

# ---------------------------------------------------------------------------
# In-memory command history (most recent first, capped at 200 entries)
# ---------------------------------------------------------------------------

COMMAND_LOG: collections.deque[dict] = collections.deque(maxlen=200)

# ---------------------------------------------------------------------------
# Core: send a QA command via TextAdmin
# ---------------------------------------------------------------------------

async def send_command(
    message: str,
    host: str = ARBITER_HOST,
    port: int = ARBITER_PORT,
) -> tuple[bool, str]:
    """Connect to ArbiterServer TextAdmin port, send UTF-16LE command line, read reply.

    Returns (success, display_text).
    The server sends ONLY 'true\\n' or 'false\\n' via TCP.  All command output
    text is printed to the ArbiterServer console window and never reaches
    this client.
    """
    try:
        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(host, port),
            timeout=5.0,
        )
        try:
            payload = (message + "\n").encode("utf-16-le")
            writer.write(payload)
            await asyncio.wait_for(writer.drain(), timeout=3.0)

            chunks = []
            try:
                while True:
                    chunk = await asyncio.wait_for(reader.read(4096), timeout=5.0)
                    if not chunk:
                        break
                    chunks.append(chunk)
            except asyncio.TimeoutError:
                pass

            resp_bytes = b"".join(chunks)
            if not resp_bytes:
                return False, "(no response)"

            resp_text = resp_bytes.decode("utf-16-le", errors="replace").rstrip("\n").rstrip("\r")
            lines = resp_text.splitlines()
            ok = lines[-1].strip().lower() == "true" if lines else False
            output_lines = (
                lines[:-1]
                if lines and lines[-1].strip().lower() in ("true", "false")
                else lines
            )
            display = "\n".join(output_lines) if output_lines else ("OK" if ok else "FAIL")
            log.info(f"TextAdmin cmd={message[:40]!r} → {'OK' if ok else 'FAIL'}")
            return ok, display
        finally:
            writer.close()
            try:
                await asyncio.wait_for(writer.wait_closed(), timeout=2.0)
            except Exception:
                pass
    except asyncio.TimeoutError:
        return False, "timeout"
    except ConnectionRefusedError:
        return False, (
            "connection refused — is ArbiterServer running? "
            "Is botIpMask set to 127.0.0.1/32?"
        )
    except OSError as e:
        return False, str(e)
    except Exception as e:
        log.exception("Unexpected error in send_command")
        return False, str(e)


def log_command(message: str, ok: bool, reply: str) -> dict:
    """Append a command result to COMMAND_LOG and return the entry."""
    entry = {"ts": time.time(), "message": message, "ok": ok, "reply": reply}
    COMMAND_LOG.appendleft(entry)
    return entry
