"""
run_partial_lf.py

Read-only. Middle path: keep part of LF (URTH proxy) and add Saab, instead of
selling all of LF. Reuses run_saab_structure's metrics, stress windows and
12-year paired bootstrap, raw and equal-drift 8%/yr. SEK, cash 0%.
"""
from __future__ import annotations

import io
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).parent))
import run_saab_structure as m

m.OPTS = {
    "With LF (today)":              {"GC_F": 10, "CASH": 10, "LLY": 25, "V": 10, "AVGO": 20, "URTH": 25},
    "Proposed + Saab 8 (no LF)":    {"GC_F": 16, "CASH": 11, "LLY": 28, "V": 12, "AVGO": 25, "SAAB": 8},
    "M1: LF10, Saab8":              {"GC_F": 8,  "CASH": 9,  "LLY": 28, "V": 12, "AVGO": 25, "URTH": 10, "SAAB": 8},
    "M2: LF15, Saab8, less AVGO":   {"GC_F": 10, "CASH": 10, "LLY": 25, "V": 10, "AVGO": 22, "URTH": 15, "SAAB": 8},
    "M3: LF15, Saab8, AVGO cap":    {"GC_F": 8,  "CASH": 9,  "LLY": 25, "V": 10, "AVGO": 25, "URTH": 15, "SAAB": 8},
}

if __name__ == "__main__":
    m.main()
