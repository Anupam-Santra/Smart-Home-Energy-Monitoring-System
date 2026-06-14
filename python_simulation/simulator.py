"""
Smart Home Energy Monitoring System
Core Simulation Engine
Author: Anupam Santra
GitHub: https://github.com/Anupam-Santra
"""

import random
import time
import math
from datetime import datetime
from dataclasses import dataclass, field
from typing import Dict, List, Optional

# ─────────────────────────────────────────────
#  APPLIANCE DEFINITIONS
# ─────────────────────────────────────────────

APPLIANCES = {
    "AC":              {"nominal_w": 1500, "voltage": 230, "icon": "❄️",  "category": "cooling"},
    "Refrigerator":    {"nominal_w": 150,  "voltage": 230, "icon": "🧊",  "category": "kitchen"},
    "Washing Machine": {"nominal_w": 500,  "voltage": 230, "icon": "🫧",  "category": "laundry"},
    "Lights":          {"nominal_w": 60,   "voltage": 230, "icon": "💡",  "category": "lighting"},
    "TV":              {"nominal_w": 120,  "voltage": 230, "icon": "📺",  "category": "entertainment"},
}

# Auto-cycle scenario definitions
SCENARIOS = [
    {
        "name": "Normal Usage",
        "description": "Typical household activity — lights, TV, fridge running.",
        "active_appliances": ["Refrigerator", "Lights", "TV"],
        "noise_factor": 0.03,
        "duration_s": 20,
    },
    {
        "name": "High Usage",
        "description": "Peak load — AC added alongside regular appliances.",
        "active_appliances": ["AC", "Refrigerator", "Lights", "TV"],
        "noise_factor": 0.05,
        "duration_s": 20,
    },
    {
        "name": "Multiple Appliances",
        "description": "All appliances running simultaneously.",
        "active_appliances": ["AC", "Refrigerator", "Washing Machine", "Lights", "TV"],
        "noise_factor": 0.04,
        "duration_s": 20,
    },
    {
        "name": "Overload Condition",
        "description": "⚠️ Overload! Current exceeds safe threshold (>10 A).",
        "active_appliances": ["AC", "Refrigerator", "Washing Machine", "Lights", "TV"],
        "noise_factor": 0.08,
        "duration_s": 15,
        "overload": True,
    },
    {
        "name": "Standby / Idle",
        "description": "Night time — only fridge on standby.",
        "active_appliances": ["Refrigerator"],
        "noise_factor": 0.02,
        "duration_s": 15,
    },
]


@dataclass
class EnergyReading:
    timestamp: str
    voltage: float
    current: float
    power: float
    energy_wh: float
    cost_inr: float
    alert: str
    scenario: str
    active_appliances: List[str]
    power_factor: float


class EnergySimulator:
    """
    Simulates real-time energy readings for a smart home.
    Supports both manual appliance control and auto-cycling scenarios.
    """

    VOLTAGE_NOMINAL = 230.0     # Indian mains voltage
    TARIFF_PER_KWH  = 8.0      # ₹/kWh default (West Bengal slab ~2025)
    OVERLOAD_CURRENT = 10.0    # Amperes
    HIGH_POWER_THRESHOLD = 2000  # Watts

    def __init__(self):
        self.tariff = self.TARIFF_PER_KWH
        self.manual_appliances: Dict[str, bool] = {k: False for k in APPLIANCES}
        self.manual_appliances["Refrigerator"] = True   # fridge always on by default

        # State
        self.cumulative_energy_wh: float = 0.0
        self.session_start = datetime.now()
        self.history: List[EnergyReading] = []
        self.current_scenario: str = "Manual"
        self.auto_cycle_active: bool = False
        self._cycle_idx: int = 0
        self._cycle_elapsed: float = 0.0
        self._last_tick = time.time()

        # Per-appliance energy tracker (for per-device breakdown)
        self.appliance_energy_wh: Dict[str, float] = {k: 0.0 for k in APPLIANCES}

    # ─── Helpers ───────────────────────────────

    def _active_appliances(self) -> List[str]:
        if self.auto_cycle_active:
            scenario = SCENARIOS[self._cycle_idx]
            return scenario["active_appliances"]
        return [k for k, v in self.manual_appliances.items() if v]

    def _noise(self, factor: float = 0.03) -> float:
        return 1.0 + random.uniform(-factor, factor)

    def _compute_power(self, active: List[str], noise: float = 0.03, overload: bool = False) -> Dict:
        base_power = sum(APPLIANCES[a]["nominal_w"] for a in active)
        if overload:
            base_power *= 1.35  # simulate overload surge
        power = base_power * self._noise(noise)
        power = max(power, 5.0)  # minimum standby draw

        voltage = self.VOLTAGE_NOMINAL * self._noise(0.01)
        power_factor = round(random.uniform(0.85, 0.98), 2)
        current = (power / (voltage * power_factor))
        current = round(current, 3)

        return {
            "voltage": round(voltage, 2),
            "current": current,
            "power": round(power, 2),
            "power_factor": power_factor,
        }

    def _determine_alert(self, current: float, power: float, overload: bool = False) -> str:
        if overload or current > self.OVERLOAD_CURRENT:
            return "🔴 OVERLOAD — Current exceeds 10A! Check your mains."
        if power > self.HIGH_POWER_THRESHOLD:
            return "🟠 HIGH POWER — Consumption above 2 kW."
        if power < 20:
            return "🟢 STANDBY — Minimal load detected."
        return "🟢 NORMAL"

    # ─── Tick — called every second ────────────

    def tick(self) -> EnergyReading:
        now = time.time()
        dt = now - self._last_tick
        self._last_tick = now

        # Advance auto-cycle timer
        overload = False
        noise = 0.03
        if self.auto_cycle_active:
            self._cycle_elapsed += dt
            scenario = SCENARIOS[self._cycle_idx]
            noise = scenario.get("noise_factor", 0.03)
            overload = scenario.get("overload", False)
            if self._cycle_elapsed >= scenario["duration_s"]:
                self._cycle_elapsed = 0.0
                self._cycle_idx = (self._cycle_idx + 1) % len(SCENARIOS)
            self.current_scenario = scenario["name"]
        else:
            self.current_scenario = "Manual"

        active = self._active_appliances()
        metrics = self._compute_power(active, noise, overload)

        # Energy accumulation (Wh) — power × time(h)
        delta_wh = metrics["power"] * (dt / 3600.0)
        self.cumulative_energy_wh += delta_wh

        # Per-appliance energy split proportionally
        if active:
            total_nom = sum(APPLIANCES[a]["nominal_w"] for a in active) or 1
            for a in active:
                share = APPLIANCES[a]["nominal_w"] / total_nom
                self.appliance_energy_wh[a] += delta_wh * share

        cost = (self.cumulative_energy_wh / 1000.0) * self.tariff
        alert = self._determine_alert(metrics["current"], metrics["power"], overload)

        reading = EnergyReading(
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            voltage=metrics["voltage"],
            current=metrics["current"],
            power=metrics["power"],
            energy_wh=round(self.cumulative_energy_wh, 4),
            cost_inr=round(cost, 4),
            alert=alert,
            scenario=self.current_scenario,
            active_appliances=list(active),
            power_factor=metrics["power_factor"],
        )
        self.history.append(reading)
        # Keep last 500 readings in memory
        if len(self.history) > 500:
            self.history = self.history[-500:]

        return reading

    # ─── Control API ────────────────────────────

    def set_appliance(self, name: str, state: bool):
        if name in self.manual_appliances:
            self.manual_appliances[name] = state

    def start_auto_cycle(self):
        self.auto_cycle_active = True
        self._cycle_idx = 0
        self._cycle_elapsed = 0.0

    def stop_auto_cycle(self):
        self.auto_cycle_active = False
        self.current_scenario = "Manual"

    def set_tariff(self, rate: float):
        self.tariff = rate

    def reset_energy(self):
        self.cumulative_energy_wh = 0.0
        self.appliance_energy_wh = {k: 0.0 for k in APPLIANCES}
        self.history = []
        self.session_start = datetime.now()

    def get_scenario_info(self) -> Optional[dict]:
        if self.auto_cycle_active:
            s = SCENARIOS[self._cycle_idx]
            remaining = s["duration_s"] - self._cycle_elapsed
            return {
                "name": s["name"],
                "description": s["description"],
                "remaining_s": max(0, remaining),
                "next": SCENARIOS[(self._cycle_idx + 1) % len(SCENARIOS)]["name"],
            }
        return None

    def get_daily_summary(self) -> dict:
        if not self.history:
            return {}
        total_wh = self.cumulative_energy_wh
        avg_power = sum(r.power for r in self.history) / len(self.history)
        peak_power = max(r.power for r in self.history)
        alerts = [r for r in self.history if "OVERLOAD" in r.alert or "HIGH" in r.alert]
        return {
            "total_kwh": round(total_wh / 1000, 4),
            "estimated_cost_inr": round((total_wh / 1000) * self.tariff, 2),
            "avg_power_w": round(avg_power, 2),
            "peak_power_w": round(peak_power, 2),
            "alert_count": len(alerts),
            "session_duration_min": round((datetime.now() - self.session_start).total_seconds() / 60, 1),
        }
