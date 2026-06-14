# Implementation Plan
## Smart Home Energy Monitoring System
**Author: Anupam Santra**

---

## Phase 1 — Environment Setup

**Objective:** Prepare your development environment so all tools are ready before writing code.

**Tasks:**
- Install Python 3.10+: https://python.org
- Install Arduino IDE 2.x: https://arduino.cc
- In Arduino IDE: add ESP32 board package via Board Manager (URL: `https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json`)
- Install Python packages: `pip install -r requirements.txt`
- Install Arduino libraries: PubSubClient, ArduinoJson (via Library Manager)
- Create the project folder structure as defined

**Expected Output:** `python main.py` runs without import errors; Arduino IDE can target ESP32.

**Common Mistakes:**
- Using Python 3.8 or below (f-strings with `=` syntax require 3.8+, ReportLab 4.x requires 3.10+)
- Not installing ESP32 board package — gives "board not found" error
- pip installing without `--break-system-packages` on Ubuntu 24

---

## Phase 2 — Sensor Setup

**Objective:** Understand the sensor hardware and wire it correctly (or set up Wokwi simulation).

**Tasks:**
- Study the ACS712-30A datasheet: sensitivity = 66mV/A, zero-current output = VCC/2 = 1.65V
- For physical: wire ACS712 OUT → 100kΩ → GPIO34; add 10kΩ bias divider + 0.1µF filter
- For Wokwi: import `wokwi/diagram.json` at https://wokwi.com/projects/new/esp32
- Verify serial output shows plausible current readings when load is connected/simulated

**Expected Output:** Serial Monitor shows `V=230.xV  I=x.xxxA  P=xxxW` updating every second.

**Common Mistakes:**
- Reading both conductors (live + neutral) with one clamp — cancels out. Clamp only the LIVE wire.
- Forgetting the bias divider — ADC reads 0 for negative AC half-cycle, giving wrong RMS
- ESP32 GPIO34/35 are input-only — do not set pinMode as OUTPUT

---

## Phase 3 — Data Collection

**Objective:** Continuously sample the ADC and produce stable, repeatable readings.

**Tasks:**
- Set `analogReadResolution(12)` and `analogSetAttenuation(ADC_11db)` in setup()
- Implement the 2000-sample loop at ~250µs intervals (~4kHz)
- Log raw ADC values to Serial to verify signal shape before RMS computation
- Confirm zero-current output is at ~2048 ADC counts (≈1.65V)

**Expected Output:** Raw ADC stream around 2048 (±noise) with no load; shifting sinusoid-like pattern with load.

**Common Mistakes:**
- ESP32 ADC has nonlinearity near 0 and 3.3V ends — keep signal in 0.5–2.5V range
- `delay()` inside the sample loop kills accuracy — use `delayMicroseconds()` only
- Not enough samples: 500 samples at 50Hz mains captures only ~5 cycles; use 2000+ for stable RMS

---

## Phase 4 — Power Calculation

**Objective:** Convert raw ADC counts to accurate RMS current and then to apparent power.

**Tasks:**
- Implement DC-removal: `v_centered = v_raw - ZERO_CURRENT`
- Implement RMS: `I_rms = sqrt(Σ(i²) / N)` where `i = v_centered / SENSITIVITY`
- Multiply by nominal voltage: `P_apparent = I_rms × 230.0`
- Print to Serial and verify against a known load (60W bulb → ~0.26A @ 230V)

**Expected Output:** With a 100W bulb: I ≈ 0.43A, P ≈ 100W (±5-10% is acceptable for clamp sensors).

**Common Mistakes:**
- Using `analogRead()` once instead of averaging — single reads are noisy and give garbage RMS
- Forgetting to divide by `SENSITIVITY` (66mV/A) — gives ampere values 15× too large
- Calibration offset not saved to NVS — drifts on every reboot

---

## Phase 5 — Energy Consumption Calculation

**Objective:** Accumulate energy (Wh) from instantaneous power readings over time.

**Tasks:**
- Track time delta between readings (`Δt` in seconds)
- Accumulate: `wh_total += P_apparent × (Δt / 3600.0)`
- Store in a persistent variable; optionally save to NVS for power-loss recovery
- In Python simulation: `delta_wh = power × (dt / 3600.0)`

**Expected Output:** After 1 hour running a 1000W load: energy_wh ≈ 1000 Wh = 1.000 kWh.

**Common Mistakes:**
- Using a fixed Δt = 1.0s but actual loop takes 1.2s — energy accumulates 20% too slowly
- Integer division for time calculations in C++ — use float or cast explicitly

---

## Phase 6 — Cost Estimation

**Objective:** Convert energy consumption into an estimated rupee cost.

**Tasks:**
- Implement: `cost_inr = (wh_total / 1000.0) × tariff_per_kwh`
- Default tariff: ₹8.0/kWh (West Bengal average, adjustable from dashboard)
- Display on OLED and publish in MQTT JSON payload
- Make tariff configurable from dashboard slider

**Expected Output:** After consuming 1 kWh: cost_inr = ₹8.00.

**Common Mistakes:**
- Using monthly tariff slabs (tiered pricing) is complex — a flat rate is acceptable for a student project
- Forgetting to divide Wh by 1000 to convert to kWh before multiplying by tariff

---

## Phase 7 — Dashboard Integration

**Objective:** Build the Plotly Dash real-time web dashboard.

**Tasks:**
- Run `python main.py` and open `http://127.0.0.1:8050`
- Verify all 6 metric cards update every second
- Test auto-cycle button — confirm scenario name changes every 15-20 seconds
- Test manual appliance toggles — power should jump when AC is turned on
- Confirm all 3 charts render and scroll with new data

**Expected Output:** Live dashboard visible in browser with all components updating.

**Common Mistakes:**
- Running dashboard from inside the `dashboard/` folder — import paths break; always run from project root: `python main.py`
- Port 8050 already in use — change port in `main.py` or kill the other process
- Browser cache showing old layout — hard refresh with Ctrl+Shift+R

---

## Phase 8 — Alert Generation

**Objective:** Detect and surface overload and high-power conditions.

**Tasks:**
- Implement threshold logic:
  - `I_rms > 10A` → OVERLOAD (red banner, buzzer, red LED)
  - `P > 2000W` → HIGH POWER (amber banner)
  - `P < 20W` → STANDBY (green banner, info only)
- In Wokwi: twist potentiometer to maximum → triggers overload LED + buzzer
- In Python simulation: Overload scenario automatically triggers OVERLOAD alert
- Confirm alert banner colour changes in dashboard

**Expected Output:** Dashboard shows red banner with "🔴 OVERLOAD" text during overload scenario.

**Common Mistakes:**
- Threshold too sensitive — minor noise triggers false alerts; add a short debounce (3-5 consecutive readings)
- Alert banner not updating — check that the interval callback output matches the div ID

---

## Phase 9 — Data Logging

**Objective:** Persist all readings to CSV and generate on-demand PDF reports.

**Tasks:**
- Verify `data/energy_log_YYYY-MM-DD.csv` is being created and appended
- Open the CSV in Excel/LibreOffice to confirm all columns are populated
- Click "📄 Generate Report" on dashboard — verify PDF appears in `outputs/`
- Open PDF and confirm: title, summary table, detailed readings table, footer

**Expected Output:** CSV with 60+ rows after 1 minute; PDF with formatted report.

**Common Mistakes:**
- CSV path relative to working directory — always run from project root
- PDF generation fails with empty history — run simulation for at least 10 seconds first
- ReportLab font issues on some systems — use only built-in fonts (Helvetica, Times-Roman)

---

## Phase 10 — GitHub Upload

**Objective:** Push a clean, well-documented repository to GitHub.

**Tasks:**
- Follow `docs/GITHUB_STRATEGY.md` step by step
- Add all screenshots to `images/` folder
- Write descriptive commit messages (see strategy doc)
- Add repository topics for discoverability
- Pin the repository on your GitHub profile

**Expected Output:** Public GitHub repository with README rendering correctly, all files present, green "Code" button visible.

**Common Mistakes:**
- Committing `data/` CSV and `outputs/` PDF files — add to `.gitignore` or keep only one sample
- Pushing API keys or Wi-Fi passwords in `energy_monitor.ino` — use placeholder strings
- README images not rendering — paths must be relative and case-sensitive on Linux GitHub servers
