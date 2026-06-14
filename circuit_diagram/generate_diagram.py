"""
Smart Home Energy Monitoring System
Circuit Diagram Generator
Author: Anupam Santra
Generates: images/circuit_diagram.png
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import matplotlib.patheffects as pe

BG   = "#0B1120"
CARD = "#1A2236"
TEAL = "#0D9488"
TEAL_LT = "#2DD4BF"
AMBER = "#F59E0B"
GREEN = "#22C55E"
RED   = "#EF4444"
WHITE = "#E2E8F0"
MUTED = "#64748B"
BLUE  = "#3B82F6"
PURPLE = "#8B5CF6"

fig, ax = plt.subplots(figsize=(16, 10))
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, 16)
ax.set_ylim(0, 10)
ax.axis("off")

# ─── Helper: draw component box ────────────────────────────
def component(ax, x, y, w, h, label, sublabel, color, icon=""):
    box = FancyBboxPatch((x, y), w, h,
                         boxstyle="round,pad=0.08",
                         linewidth=2, edgecolor=color,
                         facecolor=CARD, zorder=3)
    ax.add_patch(box)
    ax.text(x + w/2, y + h*0.65, icon + " " + label,
            ha="center", va="center", fontsize=9,
            fontweight="bold", color=color, zorder=4)
    ax.text(x + w/2, y + h*0.28, sublabel,
            ha="center", va="center", fontsize=7,
            color=MUTED, zorder=4)


def arrow(ax, x1, y1, x2, y2, color=MUTED, label=""):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(
                    arrowstyle="->",
                    color=color, lw=1.8,
                ), zorder=2)
    if label:
        mx, my = (x1+x2)/2, (y1+y2)/2
        ax.text(mx, my + 0.12, label,
                ha="center", va="bottom",
                fontsize=7, color=color, zorder=5)


def wire(ax, x1, y1, x2, y2, color=MUTED):
    ax.plot([x1, x2], [y1, y2], color=color, lw=1.5,
            zorder=2, linestyle="--", alpha=0.7)


# ── Title ────────────────────────────────────────────────────
ax.text(8, 9.6, "⚡  Smart Home Energy Monitoring System — Circuit Diagram",
        ha="center", va="center", fontsize=13, fontweight="bold",
        color=WHITE)
ax.text(8, 9.25, "Author: Anupam Santra  ·  github.com/Anupam-Santra",
        ha="center", va="center", fontsize=8, color=MUTED)

# ── Mains Supply ─────────────────────────────────────────────
component(ax, 0.2, 6.8, 1.8, 1.2, "AC MAINS", "230V / 50Hz", RED, "🔌")

# ── Current Clamp (SCT-013) ──────────────────────────────────
component(ax, 0.2, 4.6, 1.8, 1.6, "SCT-013-050", "Current Clamp\nNon-invasive", AMBER, "〰️")

# ── ACS712 (alternative) ──────────────────────────────────────
component(ax, 0.2, 2.6, 1.8, 1.6, "ACS712-30A", "Hall Effect\nCurrent Sensor", AMBER, "🔩")

# ── Analog Front End ─────────────────────────────────────────
component(ax, 2.8, 5.4, 2.0, 1.6, "Signal Cond.", "10kΩ bias divider\n0.1µF + 100kΩ filter", TEAL, "⚙️")

# ── ESP32 ────────────────────────────────────────────────────
component(ax, 5.4, 3.8, 2.8, 3.8, "ESP32-DevKitC", "Wi-Fi + ADC12bit\nGPIO34 → ADC in", TEAL_LT, "🧠")
# Internal labels
for i, lbl in enumerate(["GPIO34 → ADC", "GPIO2  → LED_OK", "GPIO4  → LED_ALT", "GPIO5  → BUZZER", "SDA/SCL → ADS1115"]):
    ax.text(6.8, 7.3 - i*0.55, lbl,
            ha="center", va="center", fontsize=6.5, color=MUTED)

# ── ADS1115 (optional) ───────────────────────────────────────
component(ax, 2.8, 3.2, 2.0, 1.6, "ADS1115", "16-bit I²C ADC\n(optional / upgrade)", PURPLE, "📡")

# ── LEDs + Buzzer ────────────────────────────────────────────
component(ax, 9.0, 7.2, 1.6, 1.2, "LED Green", "Normal status\n220Ω resistor", GREEN, "🟢")
component(ax, 9.0, 5.8, 1.6, 1.2, "LED Red", "Alert/Overload\n220Ω resistor", RED, "🔴")
component(ax, 9.0, 4.4, 1.6, 1.2, "Buzzer", "Overload alarm\n5V passive", AMBER, "🔔")

# ── OLED Display ─────────────────────────────────────────────
component(ax, 9.0, 3.0, 1.6, 1.2, "OLED 128×64", "I²C display\nV / I / P / Cost", BLUE, "🖥️")

# ── Wi-Fi / MQTT ─────────────────────────────────────────────
component(ax, 11.5, 6.4, 2.0, 1.6, "MQTT Broker", "Mosquitto\n192.168.1.10:1883", TEAL, "📡")

# ── InfluxDB ─────────────────────────────────────────────────
component(ax, 11.5, 4.6, 2.0, 1.6, "InfluxDB", "Time-series DB\nTelegraf ingestion", BLUE, "🗄️")

# ── Grafana / Dashboard ───────────────────────────────────────
component(ax, 11.5, 2.8, 2.0, 1.6, "Grafana /\nDash", "Real-time charts\nPlotly Dash (local)", GREEN, "📊")

# ── Home Assistant ────────────────────────────────────────────
component(ax, 11.5, 0.8, 2.0, 1.6, "Home Assistant", "Alerts & Automations\nEnergy Dashboard", TEAL_LT, "🏠")

# ── Python Simulation ─────────────────────────────────────────
component(ax, 2.8, 0.8, 2.0, 1.6, "Python\nSimulator", "Plotly Dash\nSimulated readings", PURPLE, "🐍")

# ── Power Supply ─────────────────────────────────────────────
component(ax, 5.4, 0.8, 2.0, 1.2, "5V Supply", "USB or adapter\nESP32 power", RED, "🔋")

# ─── ARROWS / CONNECTIONS ─────────────────────────────────────
# Mains → SCT013
arrow(ax, 1.1, 6.8, 1.1, 6.2, RED,  "AC line\n(insulated)")

# SCT013 → Signal Cond
arrow(ax, 2.0, 5.4, 2.8, 5.9, AMBER, "±1V AC")

# ACS712 → ESP32
arrow(ax, 2.0, 3.4, 5.4, 4.8, AMBER, "0–3.3V DC")

# Signal Cond → ESP32
arrow(ax, 4.8, 5.9, 5.4, 6.2, TEAL, "GPIO34")

# ADS1115 ↔ ESP32
wire(ax, 4.8, 4.0, 5.4, 4.8, PURPLE)
ax.text(5.1, 4.6, "I²C", fontsize=6.5, color=PURPLE)

# ESP32 → LEDs
arrow(ax, 8.2, 7.4, 9.0, 7.7, GREEN, "GPIO2")
arrow(ax, 8.2, 6.4, 9.0, 6.3, RED,   "GPIO4")
arrow(ax, 8.2, 5.4, 9.0, 4.9, AMBER, "GPIO5")

# ESP32 → OLED
arrow(ax, 8.2, 4.2, 9.0, 3.5, BLUE,  "I²C")

# ESP32 → Wi-Fi (MQTT)
arrow(ax, 8.2, 6.8, 11.5, 7.2, TEAL_LT, "Wi-Fi\nJSON")

# MQTT → InfluxDB
arrow(ax, 12.5, 6.4, 12.5, 6.2, BLUE, "Telegraf")

# InfluxDB → Grafana
arrow(ax, 12.5, 4.6, 12.5, 4.4, GREEN)

# Grafana → HA
arrow(ax, 12.5, 2.8, 12.5, 2.4, TEAL_LT)

# Python Sim → Dashboard
arrow(ax, 3.8, 2.4, 5.4, 1.8, PURPLE, "data")

# Power → ESP32
arrow(ax, 6.4, 2.0, 6.4, 3.8, RED, "5V")

# ── Legend ───────────────────────────────────────────────────
legend_items = [
    mpatches.Patch(color=RED,    label="Mains / Power (DANGER — non-invasive only)"),
    mpatches.Patch(color=AMBER,  label="Sensor Signal"),
    mpatches.Patch(color=TEAL,   label="ESP32 / MQTT"),
    mpatches.Patch(color=BLUE,   label="Database / Display"),
    mpatches.Patch(color=GREEN,  label="Dashboard / OK Status"),
    mpatches.Patch(color=PURPLE, label="Python Simulation / I²C"),
]
ax.legend(handles=legend_items, loc="lower left", fontsize=7,
          facecolor=CARD, edgecolor=MUTED, labelcolor=WHITE,
          bbox_to_anchor=(0.0, 0.0))

# ── Safety Warning ───────────────────────────────────────────
ax.text(8, 0.3,
        "⚠️  SAFETY: Use ONLY non-invasive clamps (SCT-013) around insulated conductors. "
        "Never expose or touch live mains terminals. Students should use Wokwi simulation or ACS712 on low-voltage circuits.",
        ha="center", va="center", fontsize=7.5, color=RED,
        style="italic", wrap=True)

plt.tight_layout(pad=0.3)
out = "images/circuit_diagram.png"
plt.savefig(out, dpi=150, bbox_inches="tight", facecolor=BG)
print(f"Circuit diagram saved to: {out}")
plt.close()
