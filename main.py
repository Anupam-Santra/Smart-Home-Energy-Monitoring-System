"""
Smart Home Energy Monitoring System
Main Entry Point
Author: Anupam Santra

Usage:
    python main.py

Then open your browser at: http://127.0.0.1:8050
"""

import sys
import os

# Ensure project root is on the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dashboard.app import app

if __name__ == "__main__":
    print("=" * 60)
    print("  ⚡ Smart Home Energy Monitoring System")
    print("  Author  : Anupam Santra")
    print("  GitHub  : github.com/Anupam-Santra")
    print("=" * 60)
    print()
    print("  Starting dashboard server...")
    print("  Open your browser at: http://127.0.0.1:8050")
    print()
    print("  Controls:")
    print("  ▶  Start Auto Cycle — cycles through 5 scenarios automatically")
    print("  ⏹  Stop Cycle      — return to manual mode")
    print("  🔌 Appliance Buttons — toggle individual appliances manually")
    print("  📄 Generate Report  — exports PDF + CSV report")
    print()
    print("  Press Ctrl+C to stop the server.")
    print("=" * 60)

    app.run(debug=False, port=8050, host="127.0.0.1")
