# Wokwi Virtual Simulation Guide

## What is Wokwi?
Wokwi (https://wokwi.com) is a free online ESP32/Arduino simulator.
It lets you run firmware and visualize sensor behavior without physical hardware.

---

## How to Run This Project on Wokwi

### Step 1 — Open Wokwi
Go to https://wokwi.com → click **"New Project"** → select **ESP32**

### Step 2 — Import the Diagram
1. In the Wokwi editor, click the **diagram.json** tab (bottom left)
2. Delete the existing content
3. Paste the contents of `diagram.json` from this folder
4. The circuit will auto-render:
   - ESP32-DevKitC
   - ACS712 Current Sensor (30A)
   - Potentiometer (load simulator — twist to simulate varying current)
   - Green LED (Normal status)
   - Red LED (Alert/Overload)
   - Buzzer (overload alarm)

### Step 3 — Upload the Firmware
1. Click the **sketch.ino** tab
2. Paste the contents of `../arduino_code/energy_monitor.ino`
3. Note: Remove or comment out the Wi-Fi/MQTT sections for Wokwi
   (Wokwi does not support external network calls)

### Step 4 — Run
1. Click the **green Play ▶ button**
2. Open the **Serial Monitor** (bottom) — you'll see live readings:
   ```
   [0h 0m 1s] V=230.5V  I=1.234A  P=284.1W  E=0.0001Wh  OK
   [0h 0m 2s] V=229.8V  I=5.678A  P=1305.9W E=0.0004Wh  ⚠️ ALERT
   ```
3. **Twist the potentiometer** to simulate different load conditions
4. When current exceeds 10A, the **red LED blinks** and **buzzer activates**

---

## What Components Are Used

| Component | Wokwi Part | Purpose |
|---|---|---|
| ESP32-DevKitC | `wokwi-esp32-devkit-v1` | Main microcontroller |
| ACS712 (30A) | `wokwi-acs712` | Current sensing |
| Potentiometer | `wokwi-potentiometer` | Simulates load change |
| Green LED | `wokwi-led` (green) | Normal operation indicator |
| Red LED | `wokwi-led` (red) | Alert/overload indicator |
| Buzzer | `wokwi-buzzer` | Audible overload alarm |

---

## Notes for Portfolio
- Take a **screenshot of the Wokwi circuit** and the **Serial Monitor output**
- Save as `images/wokwi_screenshot.png`
- This proves hardware simulation capability in your GitHub README

---

## Wokwi Share Link
After running: click **Share** → copy the project URL → paste in README.md
