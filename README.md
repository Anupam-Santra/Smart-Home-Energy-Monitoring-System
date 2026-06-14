# ⚡ Smart Home Energy Monitoring System

<p align="center">
  <img src="images/circuit_diagram.png" alt="Circuit Diagram" width="100%"/>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-ESP32-blue?style=for-the-badge&logo=espressif"/>
  <img src="https://img.shields.io/badge/Dashboard-Plotly%20Dash-cyan?style=for-the-badge&logo=plotly"/>
  <img src="https://img.shields.io/badge/Simulation-Wokwi-green?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/Protocol-MQTT-purple?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/Python-3.10%2B-yellow?style=for-the-badge&logo=python"/>
  <img src="https://img.shields.io/badge/License-MIT-orange?style=for-the-badge"/>
</p>

---

## 📌 Overview

A complete, industry-oriented IoT project that measures real-time electrical consumption, streams metrics over MQTT, visualises live and historical energy data on a local web dashboard, and triggers alerts on overload conditions — all runnable without physical hardware via a full Python simulation engine.

Built as a portfolio proof-of-work project demonstrating skills in embedded systems (ESP32), IoT protocols (MQTT), sensor interfacing (ACS712 / SCT-013), real-time dashboards (Plotly Dash), time-series data logging (CSV / InfluxDB), and automated PDF reporting.

---

## 🔴 Problem Statement

Household electricity consumption in India is largely invisible — most families only discover high usage when the monthly bill arrives. There is no real-time feedback on which appliance is consuming how much, when peak loads occur, or when abnormal draw (a failing motor, a forgotten AC) is happening.

This project delivers **utility-grade energy visibility at zero infrastructure cost** using a low-cost ESP32 microcontroller, a non-invasive current clamp, and open-source software.

---

## 🏭 Industry Relevance

| Sector | Application |
|---|---|
| Smart Homes | Per-circuit monitoring, app alerts, monthly cost reports |
| Hostels / PGs | Sub-metering for per-room billing |
| Commercial Buildings | HVAC / refrigeration monitoring, BEMS integration |
| Solar Installers | Import/export tracking, self-consumption ratio |
| Factories | Motor health monitoring via abnormal current draw |
| Utilities | CT-based AMI (Advanced Metering Infrastructure) |

Skills mapped to industry roles: **Embedded Engineer · IoT Engineer · Energy Tech · Data Engineer · Dashboard Developer**

---

## 🛠️ Components Used

### Hardware (Physical Deployment)

| Component | Purpose | Specs |
|---|---|---|
| ESP32-DevKitC | Main microcontroller | Wi-Fi, 12-bit ADC, 240 MHz |
| SCT-013-050 | Non-invasive current clamp | 50A / 1V, no mains exposure |
| ACS712-30A | Hall-effect current sensor | 30A range, 66mV/A |
| ADS1115 (optional) | 16-bit I²C ADC | Higher accuracy multi-channel |
| OLED 128×64 | Local display | I²C, SSD1306 |
| Green LED | Normal status | GPIO2 + 220Ω |
| Red LED | Alert/Overload | GPIO4 + 220Ω |
| Buzzer | Audible alarm | GPIO5 |
| 10kΩ × 2 | Bias divider | 1.65V mid-rail reference |
| 0.1µF + 100kΩ | Anti-alias filter | ~15 kHz LPF |

### Software Stack

| Layer | Technology |
|---|---|
| Firmware | Arduino Core for ESP32 (C++) |
| Protocol | MQTT (Mosquitto broker) |
| Simulation | Python 3.10+ |
| Dashboard | Plotly Dash |
| Time-series DB | InfluxDB + Telegraf (optional) |
| Visualisation | Grafana (optional) |
| Automations | Home Assistant (optional) |
| Reports | ReportLab (PDF), CSV |
| Virtual Sim | Wokwi (ESP32 online simulator) |

---

## 🏗️ Architecture

```
Sensor (ACS712 / SCT-013)
        ↓
Analog Signal Conditioning (bias divider + RC filter)
        ↓
ESP32 ADC → RMS Calculation → Power / Energy / Cost
        ↓
MQTT Publish (JSON) → home/energy/node1/c1
        ↓                              ↓
Telegraf → InfluxDB → Grafana    Python Simulation
        ↓                              ↓
Home Assistant Automations      Plotly Dash Dashboard
        ↓                              ↓
Alert Notifications            PDF + CSV Reports
```

Full architecture diagram: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)

---

## ✨ Features

- **Real-time dashboard** — Live voltage, current, power, energy, cost, power factor gauges updating every second
- **5-scenario auto-cycle** — Automatically cycles through Normal → High Usage → Multiple Appliances → Overload → Standby
- **Manual appliance control** — Toggle AC, Fridge, Washing Machine, Lights, TV independently
- **Colour-coded alert banner** — Green (Normal) / Amber (High Power) / Red (Overload) 
- **Three live charts** — Real-time power & current timeline, appliance energy donut, cumulative energy & cost area chart
- **Live readings table** — Last 10 readings with all metrics
- **Adjustable tariff** — ₹4–15/kWh slider, default ₹8 (West Bengal slab)
- **Auto CSV logging** — Every reading appended to `data/energy_log_YYYY-MM-DD.csv`
- **PDF report generation** — Styled A4 report with summary cards + detailed table, on-demand via dashboard button
- **ESP32 firmware** — Production-ready Arduino `.ino` with MQTT, RMS sampling, NVS calibration, OTA-ready
- **Wokwi simulation** — `diagram.json` importable directly into Wokwi for virtual hardware demo

---

## 📂 Folder Structure

```
Smart-Home-Energy-Monitoring-System/
│
├── arduino_code/
│   └── energy_monitor.ino          ← ESP32 firmware (MQTT + RMS + alerts)
│
├── wokwi/
│   ├── diagram.json                ← Wokwi circuit (import at wokwi.com)
│   ├── wokwi.toml                  ← Project config
│   └── WOKWI_GUIDE.md             ← Step-by-step Wokwi setup
│
├── python_simulation/
│   ├── __init__.py
│   ├── simulator.py                ← Core simulation engine
│   ├── logger.py                   ← CSV logger
│   └── report_generator.py         ← PDF report (ReportLab)
│
├── dashboard/
│   └── app.py                      ← Plotly Dash dashboard
│
├── data/
│   └── energy_log_YYYY-MM-DD.csv  ← Auto-generated daily logs
│
├── outputs/
│   └── energy_report_*.pdf        ← Generated PDF reports
│
├── images/
│   └── circuit_diagram.png        ← System circuit diagram
│
├── circuit_diagram/
│   └── generate_diagram.py        ← Circuit diagram generator script
│
├── docs/
│   └── ARCHITECTURE.md            ← Full system architecture & docs
│
├── README.md                       ← This file
├── requirements.txt                ← Python dependencies
└── main.py                         ← Single entry point → launch dashboard
```

---

## ⚙️ Setup & Installation

### Prerequisites
- Python 3.10 or higher
- pip
- A modern web browser

### Step 1 — Clone the Repository
```bash
git clone https://github.com/Anupam-Santra/Smart-Home-Energy-Monitoring-System.git
cd Smart-Home-Energy-Monitoring-System
```

### Step 2 — Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3 — Run the Dashboard
```bash
python main.py
```

### Step 4 — Open in Browser
```
http://127.0.0.1:8050
```

That's it. The simulation starts immediately.

---

## 🎮 How to Use the Dashboard

| Control | Action |
|---|---|
| **▶ Start Auto Cycle** | Cycles through all 5 scenarios automatically |
| **⏹ Stop Cycle** | Returns to manual mode |
| **🔄 Reset Data** | Clears all readings and charts |
| **Appliance Toggles** | Turn individual appliances ON/OFF (manual mode) |
| **₹/kWh Slider** | Adjust electricity tariff (₹4–15) |
| **📄 Generate Report** | Exports PDF report to `outputs/` folder |

---

## 📊 Simulation Scenarios (Auto-Cycle)

| Scenario | Appliances Active | Expected Load | Alert |
|---|---|---|---|
| Normal Usage | Fridge + Lights + TV | ~330 W | None |
| High Usage | AC + Fridge + Lights + TV | ~1,830 W | High Power |
| Multiple Appliances | All 5 | ~2,330 W | High Power |
| **Overload Condition** | All 5 + 35% surge | ~3,145 W | **🔴 OVERLOAD** |
| Standby / Idle | Fridge only | ~150 W | None |

---

## 🔌 ESP32 Hardware Setup

> ⚠️ **SAFETY FIRST** — Use only non-invasive current clamps (SCT-013) that clip around an insulated conductor. Never expose or touch mains terminals. Students: use Wokwi simulation or ACS712 on low-voltage (12V/24V) test circuits only.

### Wiring Summary

| Sensor Pin | ESP32 Pin | Notes |
|---|---|---|
| ACS712 OUT | GPIO34 | Via 100kΩ series resistor |
| ACS712 VCC | 3.3V | |
| ACS712 GND | GND | |
| Green LED A | GPIO2 | Via 220Ω resistor |
| Red LED A | GPIO4 | Via 220Ω resistor |
| Buzzer + | GPIO5 | |
| OLED SDA | GPIO21 | I²C |
| OLED SCL | GPIO22 | I²C |

### Firmware Configuration
Edit `arduino_code/energy_monitor.ino`:
```cpp
const char* WIFI_SSID = "YOUR_WIFI_SSID";
const char* WIFI_PASS = "YOUR_WIFI_PASSWORD";
const char* MQTT_HOST = "192.168.1.10";   // your broker IP
```

Upload via Arduino IDE with board: **ESP32 Dev Module**

---

## 🌐 Wokwi Virtual Simulation

1. Go to [https://wokwi.com](https://wokwi.com) → New Project → ESP32
2. Replace `diagram.json` with the contents of `wokwi/diagram.json`
3. Paste `arduino_code/energy_monitor.ino` as the sketch
4. Click **▶ Play** — twist the potentiometer to simulate load changes
5. Watch Serial Monitor for live readings; Red LED + Buzzer activate on overload

Full guide: [`wokwi/WOKWI_GUIDE.md`](wokwi/WOKWI_GUIDE.md)

---

## 📈 Sample Output

### Dashboard Metrics (Single Reading)
```
Timestamp : 2026-06-14 16:12:03
Voltage   : 231.4 V
Current   : 8.234 A
Power     : 1893.7 W
Energy    : 0.0526 Wh
Cost      : ₹ 0.0004
PF        : 0.93
Alert     : 🟠 HIGH POWER — Consumption above 2 kW.
Scenario  : High Usage
```

### CSV Log Sample
```csv
timestamp,voltage,current,power,energy_wh,cost_inr,power_factor,scenario,active_appliances,alert
2026-06-14 16:12:01,229.8,1.234,283.7,0.0001,0.0000,0.91,Normal Usage,"Refrigerator, Lights, TV",🟢 NORMAL
2026-06-14 16:12:02,231.1,8.102,1872.7,0.0006,0.0000,0.94,High Usage,"AC, Refrigerator, Lights, TV",🟠 HIGH POWER
2026-06-14 16:12:03,230.5,12.44,2865.2,0.0014,0.0000,0.87,Overload Condition,"AC, Refrigerator, Washing Machine, Lights, TV",🔴 OVERLOAD
```

---

# 📸 Dashboard Outputs & System Demonstration

This section showcases the live output of the **Smart Home Energy Monitoring System**. The dashboard provides real-time energy monitoring, appliance-level consumption visualization, overload detection, cost estimation, and historical energy analytics through an interactive Plotly Dash interface.

## ⚡ Live Energy Monitoring Dashboard

<p align="center">
  <img src="images/Smart%20Home%20Energy%20Monitoring%20System.png"
       alt="Smart Home Energy Monitoring Dashboard"
       width="100%">
</p>

<p align="center">
<b>Figure 1:</b> Real-Time Smart Home Energy Monitoring Dashboard
</p>

---

## 🎯 Dashboard Overview

The dashboard acts as the central monitoring and analytics platform of the system. It continuously processes sensor data and visualizes energy consumption patterns in real time.

### Key Modules Displayed

| Module | Purpose |
|----------|----------|
| ⚡ Live Power Monitoring | Displays current voltage, current, power, and power factor |
| 💡 Appliance Controls | Toggle individual appliances ON/OFF |
| 📈 Energy Analytics | Real-time energy consumption trends |
| 💰 Cost Estimation | Calculates electricity cost based on tariff settings |
| 🚨 Alert System | Detects abnormal power usage and overload conditions |
| 📊 Historical Charts | Tracks energy and power usage over time |
| 🔄 Scenario Simulator | Simulates multiple household energy conditions |
| 📋 Data Logging | Stores all readings for analysis and reporting |

---

## 🔄 Simulated Energy Consumption Scenarios

The system automatically cycles through realistic household energy conditions:

### 🟢 Normal Usage
- Refrigerator, Lights, and TV active
- Low-to-moderate power consumption
- No alerts generated

### 🟠 High Usage
- Air Conditioner activated
- Increased household power demand
- High-power notification displayed

### 🟡 Multiple Appliances
- Several appliances operating simultaneously
- Elevated energy consumption
- Increased cost accumulation

### 🔴 Overload Condition
- Excessive power draw detected
- Alert banner activated
- Red warning indicators enabled
- Audible alarm simulation triggered

### 🔵 Standby Mode
- Minimal energy consumption
- Essential appliances only
- Normal operating status

---

## 📊 Dashboard Analytics

The dashboard provides multiple analytical views:

### Real-Time Metrics
- Voltage (V)
- Current (A)
- Active Power (W)
- Energy Consumption (Wh/kWh)
- Power Factor
- Estimated Cost (₹)

### Visualization Components
- Live Power Timeline
- Current Consumption Graph
- Appliance Energy Distribution Chart
- Cumulative Energy Usage Analysis
- Cost Tracking Dashboard

---

## 🚨 Alert Monitoring System

The dashboard continuously evaluates system conditions and generates alerts based on predefined thresholds.

| Alert Level | Condition |
|-------------|-----------|
| 🟢 NORMAL | Safe operating range |
| 🟠 HIGH POWER | Elevated consumption detected |
| 🔴 OVERLOAD | Critical load threshold exceeded |

When overload conditions occur, the system:

- Activates visual warning indicators
- Simulates buzzer notifications
- Records the event in system logs
- Highlights abnormal consumption patterns

---

## 📁 Generated Outputs

During operation, the system automatically generates:

| Output | Description |
|----------|-------------|
| `energy_log_YYYY-MM-DD.csv` | Daily energy consumption logs |
| `energy_report_*.pdf` | Professional PDF energy reports |
| Dashboard Analytics | Live energy monitoring visualization |
| Alert Records | Overload and abnormal usage events |

---

## 🏭 Real-World Applications

This architecture can be adapted for:

- Smart Home Automation
- Energy Auditing Systems
- Commercial Building Monitoring
- Hostel and Apartment Metering
- Solar Energy Management
- Industrial Load Monitoring
- Utility Consumption Analytics

The project demonstrates practical implementation of IoT-based energy monitoring using embedded systems, real-time dashboards, MQTT communication, and automated reporting.

---

## 🔮 Future Improvements

- [ ] True power measurement using PZEM-004T v3 (Watt, PF, frequency)
- [ ] Multi-circuit support (4 clamps via ADS1115)
- [ ] Home Assistant integration (MQTT sensors + Energy Dashboard)
- [ ] InfluxDB + Grafana time-series storage and analytics
- [ ] OTA firmware updates via Arduino OTA
- [ ] Mobile push notifications (Pushover / Telegram bot)
- [ ] Solar import/export tracking (bi-directional metering)
- [ ] Monthly bill prediction with ML (Linear Regression on usage patterns)
- [ ] Per-tenant sub-metering for hostels with cost split reports

---

## 👤 Author

**Anupam Santra**
CTO & Co-Founder, Axenova Labs Pvt. Ltd.
B.Tech Computer Science | IIT Kharagpur

- GitHub: [github.com/Anupam-Santra](https://github.com/Anupam-Santra)
- LinkedIn: [linkedin.com/in/anupam-santra](https://linkedin.com/in/anupam-santra)

---

## 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

---

<p align="center">
  Made with ⚡ by Anupam Santra 
</p>
