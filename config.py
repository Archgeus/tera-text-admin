"""
config.py — Configuration defaults and logging setup for TextAdmin.
"""
from __future__ import annotations

import logging

# ---------------------------------------------------------------------------
# ArbiterServer / Dashboard defaults
# ---------------------------------------------------------------------------

ARBITER_HOST   = "127.0.0.1"
ARBITER_PORT   = 8082   # ArbiterServer TextAdmin port
DASHBOARD_HOST = "127.0.0.1"
DASHBOARD_PORT = 8083   # HTTP dashboard port

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("textadmin")
