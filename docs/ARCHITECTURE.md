# Smart Home Energy Monitoring System
## Architecture & Technical Documentation
**Author:** Anupam Santra | **Org:** Axenova Labs Pvt. Ltd.

---

## 1. System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        INPUT LAYER                                   │
│                                                                       │
│  ┌──────────────┐   ┌──────────────┐   ┌──────────────────────────┐ │
│  │ AC MAINS     │   │ Appliance    │   │  Python Simulation       │ │
│  │ 230V / 50Hz  │   │ Status       │   │  (Virtual Mode)          │ │
│  └──────┬───────┘   └──────┬───────┘   └────────────┬─────────────┘ │
│         │                  │                          │               │
└─────────┼──────────────────┼──────────────────────────┼──────────────┘
          │                  │                          │
          ▼                  ▼                          │
┌─────────────────────────────────────────┐            │
│         SENSING LAYER                    │            │
│                                          │            │
│  ┌──────────────┐  ┌──────────────────┐ │            │
│  │ SCT-013-050  │  │  ACS712-30A      │ │            │
│  │ Current Clamp│  │  Hall Effect     │ │            │
│  │ (Non-invasive│  │  Sensor          │ │            │
│  └──────┬───────┘  └────────┬─────────┘ │            │
│         └────────┬──────────┘           │            │
│                  ▼                       │            │
│  ┌───────────────────────────────────┐  │            │
│  │  Analog Signal Conditioning       │  │            │
│  │  · 10kΩ bias divider (1.65V ref) │  │            │
│  │  · 100kΩ series resistor          │  │            │
│  │  · 0.1µF anti-alias filter        │  │            │
│  └─────────────────┬─────────────────┘  │            │
└────────────────────┼────────────────────┘            │
                     │                                  │
                     ▼                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    EDGE PROCESSING LAYER                             │
│                                                                       │
│  ┌───────────────────────────────────────────────────────────────┐  │
│  │                    ESP32-DevKitC                               │  │
│  │                                                                │  │
│  │  ADC (GPIO34) → RMS Calculation → Power Estimation            │  │
│  │                                                                │  │
│  │  Algorithm:                                                    │  │
│  │  1. Sample ADC at 4kHz (2000 samples per cycle)               │  │
│  │  2. Remove DC bias: v_centered = v_raw - 1.65V                │  │
│  │  3. I_rms = sqrt(Σ(i²) / N)                                   │  │
│  │  4. P_apparent = I_rms × V_nominal (230V)                     │  │
│  │  5. E_wh += P × Δt / 3600                                     │  │
│  │  6. Cost = E_kWh × tariff (₹8/kWh)                           │  │
│  │  7. Alert if I_rms > 10A                                      │  │
│  │                                                                │  │
│  │  Outputs: JSON payload → MQTT / Serial                        │  │
│  │  {"Irms":2.3, "apparent_w":529, "wh_total":0.147, ...}       │  │
│  └───────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────┬──────────────────────────────────┘
                                   │
                    ┌──────────────┴──────────────┐
                    │           Wi-Fi              │
                    ▼                              ▼
┌──────────────────────────┐   ┌──────────────────────────────────────┐
│   COMMUNICATION LAYER     │   │       OUTPUT / ALERT LAYER           │
│                           │   │                                       │
│  ┌─────────────────────┐ │   │  ┌──────────┐  ┌──────────────────┐  │
│  │ MQTT Broker         │ │   │  │ LED Green│  │  LED Red         │  │
│  │ (Mosquitto)         │ │   │  │ (Normal) │  │  (Alert)         │  │
│  │ 192.168.1.10:1883   │ │   │  └──────────┘  └──────────────────┘  │
│  └──────────┬──────────┘ │   │  ┌──────────┐  ┌──────────────────┐  │
│             │            │   │  │  Buzzer  │  │  OLED Display   │  │
└─────────────┼────────────┘   │  │ (Alarm)  │  │  (V/I/P/Cost)   │  │
              │                │  └──────────┘  └──────────────────┘  │
              ▼                └──────────────────────────────────────┘
┌─────────────────────────────────────────────────────────────────────┐
│                    STORAGE & ANALYTICS LAYER                         │
│                                                                       │
│  ┌──────────────┐  ┌──────────────┐  ┌─────────────────────────┐   │
│  │  Telegraf    │  │  InfluxDB    │  │  CSV Logger             │   │
│  │  MQTT ingest │→ │  Time-series │  │  data/energy_log_*.csv  │   │
│  └──────────────┘  └──────┬───────┘  └─────────────────────────┘   │
│                            │                                          │
└────────────────────────────┼─────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    VISUALIZATION LAYER                               │
│                                                                       │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  Plotly Dash Dashboard (http://127.0.0.1:8050)               │   │
│  │                                                               │   │
│  │  · Real-time Power & Current chart (60s window)              │   │
│  │  · Appliance energy breakdown donut chart                    │   │
│  │  · Cumulative energy & cost area chart                       │   │
│  │  · Live readings table (last 10 rows)                        │   │
│  │  · 6 live metric cards (V, I, P, Wh, ₹, PF)                │   │
│  │  · Alert banner (colour-coded)                               │   │
│  │  · Manual appliance toggles                                  │   │
│  │  · Auto-cycle scenario control                               │   │
│  │  · PDF report generator                                      │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                                                                       │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  Grafana + InfluxDB (optional advanced setup)                │   │
│  └──────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 2. Data Flow

```
Sensor Reading (every 1 second)
        ↓
ADC Sampling (2000 samples @ 4kHz)
        ↓
RMS Calculation → I_rms (Amperes)
        ↓
Power Estimation → P = I_rms × 230V (Watts)
        ↓
Energy Accumulation → E += P × Δt / 3600 (Wh)
        ↓
Cost Calculation → Cost = E_kWh × ₹8
        ↓
Threshold Check → Alert if I > 10A or P > 2000W
        ↓
┌──────────────────────────────┐
│ Outputs (simultaneous)       │
├──────────────────────────────┤
│ • MQTT Publish (JSON)        │
│ • Serial Monitor Print       │
│ • CSV Log Append             │
│ • Dashboard Update (Dash)    │
│ • Alert LED / Buzzer         │
└──────────────────────────────┘
```

---

## 3. Auto-Cycle Scenarios

| # | Scenario | Active Appliances | Expected Power | Duration |
|---|---|---|---|---|
| 1 | Normal Usage | Fridge + Lights + TV | ~330W | 20s |
| 2 | High Usage | AC + Fridge + Lights + TV | ~1830W | 20s |
| 3 | Multiple Appliances | All 5 appliances | ~2330W | 20s |
| 4 | Overload Condition | All 5 + 35% surge | ~3145W | 15s |
| 5 | Standby / Idle | Fridge only | ~150W | 15s |

---

## 4. Component Reference

| Component | Role | Pin / Interface |
|---|---|---|
| ESP32-DevKitC | Main MCU | — |
| SCT-013-050 | Non-invasive current clamp | GPIO34 (ADC) |
| ACS712-30A | Hall-effect current sensor | GPIO34 (ADC) |
| ADS1115 | 16-bit I²C ADC (optional) | SDA/SCL |
| OLED 128×64 | Local display | SDA/SCL (I²C) |
| Green LED | Normal status indicator | GPIO2 |
| Red LED | Alert/overload indicator | GPIO4 |
| Buzzer | Audible overload alarm | GPIO5 |
| 10kΩ × 2 | Voltage bias divider (1.65V) | Analog front-end |
| 100kΩ | Series protection resistor | Analog front-end |
| 0.1µF | Anti-alias capacitor | Analog front-end |
| 10µF | Bias decoupling capacitor | Analog front-end |

---

## 5. Calculation Formulas

```
RMS Current:     I_rms = √(Σ(i²) / N)

Apparent Power:  S = I_rms × V_nominal     [VA]

Energy:          E_wh += S × Δt / 3600     [Wh]
                 E_kwh = E_wh / 1000        [kWh]

Cost:            Cost = E_kwh × tariff      [₹]
                 (Default tariff: ₹8/kWh — West Bengal slab)

Alert Condition: OVERLOAD if I_rms > 10A
                 HIGH     if S > 2000 VA
                 STANDBY  if S < 20 VA
```

---

## 6. Industry Relevance

This project mirrors real-world systems used by:

- **Smart Homes**: Non-invasive energy monitoring with app dashboards
- **Hostels/PGs**: Per-room sub-metering for fair billing
- **SMBs**: Refrigeration & HVAC monitoring to prevent failures
- **Solar Installers**: Import/export energy tracking
- **Building Automation**: BACnet/MQTT integration with BMS
- **Utilities**: CT-based AMI (Advanced Metering Infrastructure)

Skills demonstrated: Embedded firmware, IoT protocols (MQTT), time-series data, real-time dashboards, alert automation, data logging, cost analytics — directly mapping to roles in embedded engineering, IoT engineering, energy tech, and data engineering.
