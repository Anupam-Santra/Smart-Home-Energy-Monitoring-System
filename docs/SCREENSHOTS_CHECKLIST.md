# Screenshots & Proof Checklist
## Smart Home Energy Monitoring System
**Author: Anupam Santra**

Use this checklist to capture all evidence for your GitHub repository and project submission.

---

## Checklist

### 1. Project Folder Structure
- **File:** `images/folder_structure.png`
- **How:** Open your file manager or terminal and run `tree` or take a screenshot of VS Code Explorer
- **What to show:** All folders visible — arduino_code, wokwi, python_simulation, dashboard, data, outputs, images, docs

### 2. Circuit Diagram
- **File:** `images/circuit_diagram.png` ✅ (auto-generated — already done)
- **How:** Already created by `circuit_diagram/generate_diagram.py`
- **What to show:** Full system architecture from sensor to cloud

### 3. Dashboard — Normal Mode
- **File:** `images/dashboard_normal.png`
- **How:** Run `python main.py` → open browser → let it run in Normal/Standby mode → screenshot
- **What to show:** Green alert banner, metric cards, charts, appliance toggles

### 4. Dashboard — Overload Alert
- **File:** `images/dashboard_overload.png`
- **How:** Click "Start Auto Cycle" → wait for "Overload Condition" scenario → screenshot
- **What to show:** Red "🔴 OVERLOAD" banner, high current reading, all charts active

### 5. Dashboard — All Charts Visible
- **File:** `images/dashboard_charts.png`
- **How:** Scroll down to show all 3 charts in one screenshot (or use a wide browser window)
- **What to show:** Real-time power/current chart, donut chart, cumulative energy/cost chart

### 6. Appliance Toggle Demo
- **File:** `images/appliance_toggles.png`
- **How:** In manual mode, turn ON several appliances → screenshot showing some buttons active (teal) and some inactive
- **What to show:** Toggle buttons with ON/OFF states, power reading increasing as appliances are added

### 7. Wokwi Virtual Simulation
- **File:** `images/wokwi_screenshot.png`
- **How:** 
  1. Go to https://wokwi.com/projects/new/esp32
  2. Import `wokwi/diagram.json`
  3. Paste firmware from `arduino_code/energy_monitor.ino`
  4. Click ▶ Play
  5. Twist potentiometer to maximum (overload)
  6. Screenshot showing: circuit + Serial Monitor + red LED blinking
- **What to show:** Full Wokwi interface with circuit, Serial Monitor output, and alert condition

### 8. Serial Monitor Output (Wokwi or Arduino IDE)
- **File:** `images/serial_monitor.png`
- **How:** Screenshot of Serial Monitor tab in Wokwi or Arduino IDE showing live readings
- **What to show:** Multiple lines of `[xh xm xs] V=xxx.xV  I=x.xxxA  P=xxx.xW`

### 9. Generated PDF Report
- **File:** `images/pdf_report.png`
- **How:** 
  1. Run simulation for 1-2 minutes
  2. Click "📄 Generate Report" on dashboard
  3. Open the PDF from `outputs/` folder
  4. Screenshot the first page
- **What to show:** Title, summary cards table, detailed readings table with colour-coded alerts

### 10. CSV Log File
- **File:** `images/csv_log.png`
- **How:** Open `data/energy_log_YYYY-MM-DD.csv` in Excel or LibreOffice Calc → screenshot
- **What to show:** Header row + first 10-15 rows of data with all columns visible

### 11. GitHub Repository Preview
- **File:** `images/github_preview.png`
- **How:** After pushing to GitHub, screenshot the repository homepage
- **What to show:** README rendering with badges, folder structure visible, description and topics set

---

## Tips for Good Screenshots

- Use **full-screen browser** for dashboard screenshots (F11 for fullscreen)
- Set browser zoom to **90%** to fit more content
- Use **Windows Snipping Tool** (Win+Shift+S) or **macOS Screenshot** (Cmd+Shift+4)
- For dark-themed screenshots, make sure your monitor **brightness is adequate**
- Name files exactly as listed above — the README references these paths

---

## Adding Screenshots to README

After capturing, the README already has this section with placeholder paths:

```markdown
## 📸 Screenshots

| Dashboard Normal | Dashboard Overload |
|---|---|
| ![Normal](images/dashboard_normal.png) | ![Overload](images/dashboard_overload.png) |

| Charts | Wokwi Simulation |
|---|---|
| ![Charts](images/dashboard_charts.png) | ![Wokwi](images/wokwi_screenshot.png) |
```

Add this block to your README under the "Sample Output" section.
