# GitHub Upload Strategy
## Smart Home Energy Monitoring System
**Author: Anupam Santra**

---

## Repository Details

| Field | Value |
|---|---|
| **Repository Name** | `Smart-Home-Energy-Monitoring-System` |
| **Description** | Real-time IoT energy monitoring with ESP32, ACS712, MQTT, Plotly Dash dashboard, auto-cycle simulation, PDF reports — Python + Arduino |
| **Visibility** | Public |
| **Topics / Tags** | `iot` `esp32` `energy-monitoring` `mqtt` `plotly-dash` `arduino` `python` `smart-home` `wokwi` `embedded-systems` `real-time-dashboard` `acs712` `home-automation` |

---

## Step-by-Step GitHub Upload

### Step 1 — Create Repository on GitHub
1. Go to https://github.com/new
2. Repository name: `Smart-Home-Energy-Monitoring-System`
3. Description: (paste from table above)
4. Set to **Public**
5. Do NOT initialise with README (we already have one)
6. Click **Create repository**

### Step 2 — Initialise Local Git
```bash
cd Smart-Home-Energy-Monitoring-System
git init
git remote add origin https://github.com/Anupam-Santra/Smart-Home-Energy-Monitoring-System.git
```

### Step 3 — Create .gitignore
```bash
cat > .gitignore << 'EOF'
__pycache__/
*.pyc
*.pyo
.env
*.egg-info/
dist/
build/
.DS_Store
Thumbs.db
data/*.csv
outputs/*.pdf
EOF
```

### Step 4 — Stage and Commit
```bash
git add .
git commit -m "feat: initial release — Smart Home Energy Monitoring System

- Plotly Dash real-time dashboard (local, 1s update)
- 5-scenario auto-cycle simulation engine
- Manual appliance toggle control (AC/Fridge/WM/Lights/TV)
- ACS712 + ESP32 firmware with MQTT publish
- Wokwi circuit diagram (ESP32 + ACS712 + LEDs + Buzzer)
- Auto CSV logging + on-demand PDF report generation
- Circuit diagram PNG (matplotlib)
- Full architecture docs + README
- MIT License"
```

### Step 5 — Push to GitHub
```bash
git branch -M main
git push -u origin main
```

### Step 6 — Add Topics
1. Go to your repo page on GitHub
2. Click the gear icon next to **About**
3. Add all topics from the table above

### Step 7 — Add Screenshots
After capturing screenshots (see README checklist):
```bash
git add images/
git commit -m "docs: add dashboard screenshots and Wokwi demo"
git push
```

---

## Commit Plan (Recommended Approach)

If you want to show professional commit history:

```
Commit 1: chore: project structure and requirements
Commit 2: feat: core simulation engine (simulator.py)
Commit 3: feat: CSV logger and PDF report generator
Commit 4: feat: Plotly Dash real-time dashboard
Commit 5: feat: ESP32 Arduino firmware with MQTT
Commit 6: feat: Wokwi circuit diagram and setup guide
Commit 7: docs: circuit diagram PNG, architecture docs
Commit 8: docs: README with badges, setup guide, usage
Commit 9: docs: add screenshots and sample outputs
```

---

## Making Your Repo Stand Out

1. **Pin it** on your GitHub profile
2. **Add a demo GIF** — use [ScreenToGif](https://www.screentogif.com/) to record your dashboard running, then add as `images/demo.gif` and embed in README
3. **GitHub Pages** — Not applicable (Python app), but you can deploy the Dash app to [Render.com](https://render.com) free tier and add the live URL to your repo
4. **Wokwi Share** — After running on Wokwi, click Share and paste the public URL into your README
5. **Star target** — Add your project to relevant GitHub topics for discoverability

---

## .gitignore (Full Version)

```gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.env
.venv/
env/
venv/
*.egg-info/
dist/
build/
.pytest_cache/

# Generated outputs (optional — you may want to commit sample outputs)
# data/*.csv
# outputs/*.pdf

# OS
.DS_Store
Thumbs.db
desktop.ini

# IDE
.vscode/
.idea/
*.swp
*.swo

# Logs
*.log
```
