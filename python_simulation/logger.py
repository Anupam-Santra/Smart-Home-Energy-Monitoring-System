"""
Smart Home Energy Monitoring System
CSV Data Logger
Author: Anupam Santra

Fix: explicit UTF-8 encoding on all file opens to avoid
     UnicodeEncodeError on Windows (default CP1252 cannot
     encode emoji characters in alert strings).
     Alert text is also emoji-stripped for clean CSV output.
"""

import csv
import re
from datetime import datetime
from pathlib import Path
from typing import List
from python_simulation.simulator import EnergyReading

LOG_DIR = Path(__file__).parent.parent / "data"
LOG_DIR.mkdir(exist_ok=True)

FIELDNAMES = [
    "timestamp", "voltage", "current", "power",
    "energy_wh", "cost_inr", "power_factor",
    "scenario", "active_appliances", "alert"
]


def _clean(text: str) -> str:
    """Strip emoji and non-ASCII characters for safe CSV writing on Windows."""
    # Remove anything outside the Basic Latin + Latin-1 Supplement range
    return re.sub(r"[^\x00-\xFF]", "", text).strip()


def get_log_path() -> Path:
    date_str = datetime.now().strftime("%Y-%m-%d")
    return LOG_DIR / f"energy_log_{date_str}.csv"


def append_reading(reading: EnergyReading):
    path = get_log_path()
    write_header = not path.exists()
    # encoding="utf-8" ensures emoji in alert strings never crash on Windows
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        if write_header:
            writer.writeheader()
        writer.writerow({
            "timestamp":        reading.timestamp,
            "voltage":          reading.voltage,
            "current":          reading.current,
            "power":            reading.power,
            "energy_wh":        reading.energy_wh,
            "cost_inr":         reading.cost_inr,
            "power_factor":     reading.power_factor,
            "scenario":         reading.scenario,
            "active_appliances": ", ".join(reading.active_appliances),
            # Store clean plain-text alert (no emoji) so Excel opens fine
            "alert":            _clean(reading.alert),
        })


def load_today_logs() -> List[dict]:
    path = get_log_path()
    if not path.exists():
        return []
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def get_all_log_files() -> List[Path]:
    return sorted(LOG_DIR.glob("energy_log_*.csv"), reverse=True)
