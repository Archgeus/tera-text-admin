"""
textadmin.py — Entry point for the TERA TextAdmin client / mini dashboard.

Delegates to the modular package:
  config.py    — host/port constants and logging
  client.py    — UTF-16LE TCP protocol, send_command(), COMMAND_LOG
  dashboard.py — embedded HTML for the web UI
  server.py    — async HTTP server (GET /, /api/history, POST /api/broadcast)
  cli.py       — argparse CLI (sub-commands: send, serve)

Usage:
  python textadmin.py send "connection"
  python textadmin.py serve
  python textadmin.py serve --host 0.0.0.0 --port 8083 --arbiter-port 8082

Full command reference: see textadmin_commands.txt
"""
from cli import main

if __name__ == "__main__":
    main()
