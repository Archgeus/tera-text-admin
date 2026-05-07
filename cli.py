"""
cli.py — Command-line interface for TextAdmin.

Sub-commands:
  send  <message>   Send a single QA command to ArbiterServer and exit.
  serve             Start the HTTP dashboard server.
"""
from __future__ import annotations

import argparse
import asyncio
import sys

from client import send_command
from config import ARBITER_HOST, ARBITER_PORT, DASHBOARD_HOST, DASHBOARD_PORT
from server import serve


async def _send_cli(message: str, arbiter_host: str, arbiter_port: int) -> bool:
    ok, reply = await send_command(message, arbiter_host, arbiter_port)
    print(f"{'OK' if ok else 'FAIL'}: {reply!r}")
    return ok


def main() -> None:
    parser = argparse.ArgumentParser(description="TERA TextAdmin client")
    parser.add_argument("--arbiter-host", default=ARBITER_HOST)
    parser.add_argument("--arbiter-port", type=int, default=ARBITER_PORT)
    sub = parser.add_subparsers(dest="cmd")

    p_send = sub.add_parser("send", help="Send a single QA command and exit")
    p_send.add_argument("message", help='QA command to send (e.g. "turn_netm on")')

    p_serve = sub.add_parser("serve", help="Run the HTTP dashboard")
    p_serve.add_argument("--host", default=DASHBOARD_HOST)
    p_serve.add_argument("--port", type=int, default=DASHBOARD_PORT)

    args = parser.parse_args()

    if args.cmd == "send":
        ok = asyncio.run(_send_cli(args.message, args.arbiter_host, args.arbiter_port))
        sys.exit(0 if ok else 1)

    elif args.cmd == "serve":
        try:
            asyncio.run(
                serve(
                    dashboard_host=args.host,
                    dashboard_port=args.port,
                    arbiter_host=args.arbiter_host,
                    arbiter_port=args.arbiter_port,
                )
            )
        except KeyboardInterrupt:
            pass

    else:
        parser.print_help()
