"""EcoSmart src package bootstrap.

Ensures that modules located inside ``src`` (like ``ecosmart_agent``)
remain importable both during tests and when running ``uvicorn src.server:app``.
"""

from __future__ import annotations

import sys
from pathlib import Path

_SRC_DIR = Path(__file__).resolve().parent
if str(_SRC_DIR) not in sys.path:  # pragma: no cover - simple bootstrap
	sys.path.insert(0, str(_SRC_DIR))

__all__ = []
