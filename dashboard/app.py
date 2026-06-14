"""
Smart Home Energy Monitoring System
Plotly Dash Real-Time Dashboard
Author: Anupam Santra
GitHub: https://github.com/Anupam-Santra
Run:  python main.py  →  open http://127.0.0.1:8050
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dash import Dash, dcc, html, Input, Output, State, callback_context, no_update
import plotly.graph_objs as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from datetime import datetime

from python_simulation.simulator import EnergySimulator, APPLIANCES, SCENARIOS
from python_simulation.logger import append_reading
from python_simulation.report_generator import generate_pdf_report

# ─────────────────────────────────────────────
#  GLOBAL SIMULATOR INSTANCE
# ─────────────────────────────────────────────
sim = EnergySimulator()

# ─────────────────────────────────────────────
#  COLOUR TOKENS
# ─────────────────────────────────────────────
C = {
    "bg":       "#0B1120",
    "surface":  "#111827",
    "card":     "#1A2236",
    "border":   "#1E3A5F",
    "teal":     "#0D9488",
    "teal_lt":  "#2DD4BF",
    "amber":    "#F59E0B",
    "red":      "#EF4444",
    "green":    "#22C55E",
    "text":     "#E2E8F0",
    "muted":    "#64748B",
    "white":    "#FFFFFF",
}

# ─────────────────────────────────────────────
#  APP INIT
# ─────────────────────────────────────────────
app = Dash(
    __name__,
    title="⚡ Smart Home Energy Monitor",
    suppress_callback_exceptions=True,
)

# ─────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────

def card(children, style=None):
    base = {
        "background": C["card"],
        "border": f"1px solid {C['border']}",
        "borderRadius": "12px",
        "padding": "20px",
        "marginBottom": "16px",
    }
    if style:
        base.update(style)
    return html.Div(children, style=base)


def metric_card(label, value, unit, color=None, icon=""):
    return html.Div([
        html.Div(icon + " " + label, style={
            "fontSize": "11px", "color": C["muted"],
            "textTransform": "uppercase", "letterSpacing": "1px", "marginBottom": "8px"
        }),
        html.Div([
            html.Span(value, style={
                "fontSize": "28px", "fontWeight": "700",
                "color": color or C["teal_lt"], "fontFamily": "'Courier New', monospace"
            }),
            html.Span(" " + unit, style={"fontSize": "13px", "color": C["muted"], "marginLeft": "4px"}),
        ]),
    ], style={
        "background": C["card"],
        "border": f"1px solid {C['border']}",
        "borderRadius": "12px",
        "padding": "18px 20px",
        "flex": "1",
        "minWidth": "140px",
    })


def appliance_toggle(name: str):
    info = APPLIANCES[name]
    return html.Div([
        html.Div([
            html.Span(info["icon"], style={"fontSize": "22px", "marginRight": "8px"}),
            html.Span(name, style={"fontSize": "13px", "fontWeight": "600", "color": C["text"]}),
        ], style={"display": "flex", "alignItems": "center", "marginBottom": "6px"}),
        html.Div(f"{info['nominal_w']} W", style={"fontSize": "11px", "color": C["muted"], "marginBottom": "10px"}),
        html.Button(
            "ON",
            id=f"toggle-{name.replace(' ', '-')}",
            n_clicks=0,
            style={
                "width": "100%", "padding": "8px 0",
                "background": C["teal"] if sim.manual_appliances.get(name, False) else C["surface"],
                "color": C["white"],
                "border": f"1px solid {C['teal']}",
                "borderRadius": "8px", "cursor": "pointer",
                "fontSize": "12px", "fontWeight": "700",
                "transition": "all 0.2s",
            }
        ),
    ], style={
        "background": C["surface"],
        "border": f"1px solid {C['border']}",
        "borderRadius": "10px",
        "padding": "14px",
        "minWidth": "130px",
        "flex": "1",
    })


# ─────────────────────────────────────────────
#  LAYOUT
# ─────────────────────────────────────────────

app.layout = html.Div([

    # Hidden stores
    dcc.Store(id="store-history", data=[]),
    dcc.Store(id="store-auto-cycle", data=False),
    dcc.Store(id="store-report-msg", data=""),
    dcc.Interval(id="interval", interval=1000, n_intervals=0),   # 1-second tick

    # ── Top Bar ──────────────────────────────────────────────
    html.Div([
        html.Div([
            html.Span("⚡", style={"fontSize": "28px", "marginRight": "10px"}),
            html.Div([
                html.Div("Smart Home Energy Monitor",
                         style={"fontSize": "20px", "fontWeight": "800", "color": C["white"]}),
                html.Div("Real-time IoT Simulation Dashboard · Anupam Santra · Axenova Labs",
                         style={"fontSize": "11px", "color": C["muted"]}),
            ]),
        ], style={"display": "flex", "alignItems": "center"}),
        html.Div([
            html.Div(id="live-clock",
                     style={"fontSize": "13px", "color": C["teal_lt"], "fontFamily": "monospace"}),
        ]),
    ], style={
        "display": "flex", "justifyContent": "space-between", "alignItems": "center",
        "background": C["surface"],
        "padding": "16px 28px",
        "borderBottom": f"1px solid {C['border']}",
        "position": "sticky", "top": "0", "zIndex": "100",
    }),

    # ── Main Content ─────────────────────────────────────────
    html.Div([

        # Alert Banner
        html.Div(id="alert-banner", style={"marginBottom": "16px"}),

        # ── Row 1: Live Metrics ───────────────────────────────
        html.Div([
            html.Div(id="metric-voltage"),
            html.Div(id="metric-current"),
            html.Div(id="metric-power"),
            html.Div(id="metric-energy"),
            html.Div(id="metric-cost"),
            html.Div(id="metric-pf"),
        ], style={"display": "flex", "gap": "12px", "flexWrap": "wrap", "marginBottom": "16px"}),

        # ── Row 2: Control Panel + Scenario Info ─────────────
        html.Div([

            # Control Panel
            card([
                html.Div("🎛️ Control Panel", style={
                    "fontSize": "13px", "fontWeight": "700",
                    "color": C["teal_lt"], "marginBottom": "14px",
                    "textTransform": "uppercase", "letterSpacing": "1px",
                }),

                # Auto Cycle / Stop
                html.Div([
                    html.Button("▶ Start Auto Cycle", id="btn-auto-cycle", n_clicks=0, style={
                        "padding": "10px 18px", "background": C["teal"],
                        "color": C["white"], "border": "none",
                        "borderRadius": "8px", "cursor": "pointer",
                        "fontWeight": "700", "fontSize": "13px", "marginRight": "8px",
                    }),
                    html.Button("⏹ Stop Cycle", id="btn-stop-cycle", n_clicks=0, style={
                        "padding": "10px 18px", "background": C["surface"],
                        "color": C["text"], "border": f"1px solid {C['border']}",
                        "borderRadius": "8px", "cursor": "pointer",
                        "fontWeight": "700", "fontSize": "13px", "marginRight": "8px",
                    }),
                    html.Button("🔄 Reset Data", id="btn-reset", n_clicks=0, style={
                        "padding": "10px 18px", "background": C["surface"],
                        "color": C["amber"], "border": f"1px solid {C['amber']}",
                        "borderRadius": "8px", "cursor": "pointer",
                        "fontWeight": "700", "fontSize": "13px",
                    }),
                ], style={"marginBottom": "16px"}),

                # Tariff Slider
                html.Div([
                    html.Div([
                        html.Span("₹/kWh Tariff Rate: ", style={"color": C["muted"], "fontSize": "12px"}),
                        html.Span(id="tariff-display", style={"color": C["teal_lt"], "fontWeight": "700", "fontSize": "13px"}),
                    ], style={"marginBottom": "6px"}),
                    dcc.Slider(
                        id="tariff-slider",
                        min=4, max=15, step=0.5, value=8.0,
                        marks={4: "₹4", 8: "₹8", 12: "₹12", 15: "₹15"},
                        tooltip={"placement": "bottom"},
                    ),
                ], style={"marginBottom": "16px"}),

                # Report Button
                html.Div([
                    html.Button("📄 Generate Report (PDF + CSV)", id="btn-report", n_clicks=0, style={
                        "width": "100%", "padding": "12px 0",
                        "background": "linear-gradient(135deg, #0D9488, #0891B2)",
                        "color": C["white"], "border": "none",
                        "borderRadius": "8px", "cursor": "pointer",
                        "fontWeight": "700", "fontSize": "13px",
                    }),
                    html.Div(id="report-status", style={
                        "marginTop": "8px", "fontSize": "12px",
                        "color": C["green"], "textAlign": "center",
                    }),
                ]),
            ], style={"flex": "1", "minWidth": "280px"}),

            # Scenario Info Panel
            card([
                html.Div("🔬 Simulation Scenario", style={
                    "fontSize": "13px", "fontWeight": "700",
                    "color": C["teal_lt"], "marginBottom": "14px",
                    "textTransform": "uppercase", "letterSpacing": "1px",
                }),
                html.Div(id="scenario-info"),
                html.Div(style={"height": "16px"}),
                html.Div("All Scenarios (Auto Cycle Order):", style={
                    "fontSize": "11px", "color": C["muted"], "marginBottom": "8px"
                }),
                html.Div([
                    html.Div([
                        html.Span(f"{i+1}. ", style={"color": C["teal"], "fontWeight": "700"}),
                        html.Span(s["name"], style={"color": C["text"], "fontSize": "12px"}),
                        html.Br(),
                        html.Span(s["description"], style={"color": C["muted"], "fontSize": "10px"}),
                    ], style={"marginBottom": "8px"})
                    for i, s in enumerate(SCENARIOS)
                ]),
            ], style={"flex": "1", "minWidth": "280px"}),

        ], style={"display": "flex", "gap": "16px", "flexWrap": "wrap"}),

        # ── Row 3: Appliance Toggles ──────────────────────────
        card([
            html.Div("🔌 Manual Appliance Control", style={
                "fontSize": "13px", "fontWeight": "700",
                "color": C["teal_lt"], "marginBottom": "14px",
                "textTransform": "uppercase", "letterSpacing": "1px",
            }),
            html.Div("Auto-cycle overrides manual toggles when active.", style={
                "fontSize": "11px", "color": C["amber"], "marginBottom": "12px",
            }),
            html.Div([appliance_toggle(name) for name in APPLIANCES],
                     id="appliance-grid",
                     style={"display": "flex", "gap": "12px", "flexWrap": "wrap"}),
        ]),

        # ── Row 4: Charts ─────────────────────────────────────
        html.Div([

            # Power + Current timeline
            card([
                html.Div("📈 Real-Time Power & Current (Last 60 s)", style={
                    "fontSize": "13px", "fontWeight": "700",
                    "color": C["teal_lt"], "marginBottom": "10px",
                }),
                dcc.Graph(id="chart-realtime",
                          config={"displayModeBar": False},
                          style={"height": "260px"}),
            ], style={"flex": "2", "minWidth": "340px"}),

            # Appliance breakdown donut
            card([
                html.Div("🍩 Energy Breakdown by Appliance", style={
                    "fontSize": "13px", "fontWeight": "700",
                    "color": C["teal_lt"], "marginBottom": "10px",
                }),
                dcc.Graph(id="chart-donut",
                          config={"displayModeBar": False},
                          style={"height": "260px"}),
            ], style={"flex": "1", "minWidth": "260px"}),

        ], style={"display": "flex", "gap": "16px", "flexWrap": "wrap"}),

        # Cumulative energy + cost area chart
        card([
            html.Div("📊 Cumulative Energy Consumption & Estimated Cost", style={
                "fontSize": "13px", "fontWeight": "700",
                "color": C["teal_lt"], "marginBottom": "10px",
            }),
            dcc.Graph(id="chart-cumulative",
                      config={"displayModeBar": False},
                      style={"height": "220px"}),
        ]),

        # ── Row 5: Live Log Table ─────────────────────────────
        card([
            html.Div("📋 Live Readings Log (Last 10)", style={
                "fontSize": "13px", "fontWeight": "700",
                "color": C["teal_lt"], "marginBottom": "10px",
            }),
            html.Div(id="live-table"),
        ]),

    ], style={"padding": "20px 28px", "maxWidth": "1400px", "margin": "0 auto"}),

], style={
    "background": C["bg"],
    "minHeight": "100vh",
    "fontFamily": "'Inter', 'Segoe UI', sans-serif",
    "color": C["text"],
})


# ─────────────────────────────────────────────
#  CALLBACKS
# ─────────────────────────────────────────────

# ── Appliance toggle buttons ──────────────────
for _name in APPLIANCES:
    _btn_id = f"toggle-{_name.replace(' ', '-')}"

    @app.callback(
        Output(_btn_id, "style"),
        Output(_btn_id, "children"),
        Input(_btn_id, "n_clicks"),
        State("store-auto-cycle", "data"),
        prevent_initial_call=True,
    )
    def _toggle_appliance(n, auto_active, _name=_name, _btn_id=_btn_id):
        is_on = sim.manual_appliances.get(_name, False)
        new_state = not is_on
        sim.set_appliance(_name, new_state)
        label = "ON" if new_state else "OFF"
        style = {
            "width": "100%", "padding": "8px 0",
            "background": C["teal"] if new_state else C["surface"],
            "color": C["white"],
            "border": f"1px solid {C['teal']}",
            "borderRadius": "8px", "cursor": "pointer",
            "fontSize": "12px", "fontWeight": "700",
        }
        return style, label


# ── Auto cycle control ────────────────────────
@app.callback(
    Output("store-auto-cycle", "data"),
    Input("btn-auto-cycle", "n_clicks"),
    Input("btn-stop-cycle",  "n_clicks"),
    Input("btn-reset",       "n_clicks"),
    State("store-auto-cycle", "data"),
    prevent_initial_call=True,
)
def handle_cycle_controls(start_n, stop_n, reset_n, auto_active):
    ctx = callback_context.triggered[0]["prop_id"].split(".")[0]
    if ctx == "btn-auto-cycle":
        sim.start_auto_cycle()
        return True
    elif ctx == "btn-stop-cycle":
        sim.stop_auto_cycle()
        return False
    elif ctx == "btn-reset":
        sim.stop_auto_cycle()
        sim.reset_energy()
        return False
    return auto_active


# ── Tariff slider ─────────────────────────────
@app.callback(
    Output("tariff-display", "children"),
    Input("tariff-slider", "value"),
)
def update_tariff(val):
    sim.set_tariff(val)
    return f"₹ {val:.1f}"


# ── Report generation ─────────────────────────
@app.callback(
    Output("report-status", "children"),
    Input("btn-report", "n_clicks"),
    prevent_initial_call=True,
)
def generate_report(n):
    if not sim.history:
        return "⚠️ No data yet — run the simulation first."
    summary = sim.get_daily_summary()
    # Convert EnergyReading objects to dicts for report generator
    history_dicts = [
        {
            "timestamp": r.timestamp, "voltage": r.voltage, "current": r.current,
            "power": r.power, "energy_wh": r.energy_wh, "cost_inr": r.cost_inr,
            "power_factor": r.power_factor, "alert": r.alert,
        }
        for r in sim.history
    ]
    path = generate_pdf_report(history_dicts, summary, sim.tariff)
    filename = os.path.basename(path)
    return f"✅ Report saved: outputs/{filename}"


# ── Main interval tick ────────────────────────
@app.callback(
    Output("store-history", "data"),
    Output("live-clock",    "children"),
    Output("alert-banner",  "children"),
    Output("metric-voltage",  "children"),
    Output("metric-current",  "children"),
    Output("metric-power",    "children"),
    Output("metric-energy",   "children"),
    Output("metric-cost",     "children"),
    Output("metric-pf",       "children"),
    Output("scenario-info",   "children"),
    Output("chart-realtime",  "figure"),
    Output("chart-donut",     "figure"),
    Output("chart-cumulative","figure"),
    Output("live-table",      "children"),
    Input("interval", "n_intervals"),
    State("store-history", "data"),
    State("store-auto-cycle", "data"),
)
def tick_update(n, history, auto_active):
    reading = sim.tick()
    append_reading(reading)

    # Store only last 120 readings in browser store
    entry = {
        "t": reading.timestamp[-8:],  # HH:MM:SS
        "ts": reading.timestamp,
        "v": reading.voltage,
        "i": reading.current,
        "p": reading.power,
        "e": reading.energy_wh,
        "c": reading.cost_inr,
        "pf": reading.power_factor,
        "alert": reading.alert,
        "scenario": reading.scenario,
    }
    history = (history or [])[-119:] + [entry]

    # ── Clock ─────────────────────────────────
    clock = datetime.now().strftime("%A, %d %b %Y  |  %H:%M:%S")

    # ── Alert Banner ──────────────────────────
    alert_txt = reading.alert
    if "OVERLOAD" in alert_txt:
        banner_color, banner_bg = C["red"], "#2D0A0A"
    elif "HIGH" in alert_txt:
        banner_color, banner_bg = C["amber"], "#2D1A00"
    else:
        banner_color, banner_bg = C["green"], "#0A2D1A"

    banner = html.Div(
        alert_txt,
        style={
            "padding": "12px 20px",
            "background": banner_bg,
            "border": f"1px solid {banner_color}",
            "borderRadius": "10px",
            "color": banner_color,
            "fontWeight": "700",
            "fontSize": "14px",
            "letterSpacing": "0.5px",
        }
    )

    # ── Metric Cards ──────────────────────────
    mv = metric_card("Voltage",       f"{reading.voltage:.1f}",  "V",   C["teal_lt"],  "⚡")
    mi = metric_card("Current",       f"{reading.current:.3f}", "A",   C["amber"],    "〰️")
    mp = metric_card("Power",         f"{reading.power:.1f}",   "W",   C["teal_lt"],  "🔌")
    me = metric_card("Energy",        f"{reading.energy_wh:.3f}","Wh", C["green"],    "📦")
    mc = metric_card("Cost (session)",f"₹{reading.cost_inr:.4f}","",  C["amber"],    "💰")
    mpf = metric_card("Power Factor", f"{reading.power_factor:.2f}","", C["muted"],  "📐")

    # ── Scenario Info ─────────────────────────
    sc_info = sim.get_scenario_info()
    if sc_info:
        scenario_div = html.Div([
            html.Div([
                html.Span("▶ ACTIVE: ", style={"color": C["green"], "fontWeight": "700", "fontSize": "12px"}),
                html.Span(sc_info["name"], style={"color": C["white"], "fontWeight": "700", "fontSize": "14px"}),
            ], style={"marginBottom": "6px"}),
            html.Div(sc_info["description"], style={"color": C["muted"], "fontSize": "12px", "marginBottom": "10px"}),
            html.Div([
                html.Div("Time remaining in scenario:", style={"color": C["muted"], "fontSize": "11px"}),
                html.Div(f"{sc_info['remaining_s']:.0f}s", style={
                    "color": C["teal_lt"], "fontSize": "22px",
                    "fontWeight": "700", "fontFamily": "monospace",
                }),
            ], style={"marginBottom": "10px"}),
            html.Div(f"Next → {sc_info['next']}", style={"color": C["muted"], "fontSize": "11px"}),
        ])
    else:
        active = sim._active_appliances()
        scenario_div = html.Div([
            html.Div("⏸ MANUAL MODE", style={"color": C["amber"], "fontWeight": "700", "marginBottom": "8px"}),
            html.Div("Use appliance toggles below to control load.", style={"color": C["muted"], "fontSize": "12px", "marginBottom": "10px"}),
            html.Div("Active: " + (", ".join(active) if active else "None"), style={"color": C["text"], "fontSize": "12px"}),
        ])

    # ── Real-time Chart ───────────────────────
    times  = [h["t"] for h in history]
    powers = [h["p"] for h in history]
    currents = [h["i"] for h in history]

    rt_fig = make_subplots(specs=[[{"secondary_y": True}]])
    rt_fig.add_trace(go.Scatter(
        x=times, y=powers, name="Power (W)",
        line={"color": C["teal_lt"], "width": 2},
        fill="tozeroy", fillcolor="rgba(13,148,136,0.15)",
    ), secondary_y=False)
    rt_fig.add_trace(go.Scatter(
        x=times, y=currents, name="Current (A)",
        line={"color": C["amber"], "width": 1.5, "dash": "dot"},
    ), secondary_y=True)

    _chart_layout(rt_fig)
    rt_fig.update_yaxes(title_text="Power (W)", secondary_y=False,
                        color=C["muted"], gridcolor=C["border"])
    rt_fig.update_yaxes(title_text="Current (A)", secondary_y=True,
                        color=C["amber"], gridcolor="rgba(0,0,0,0)")

    # ── Donut Chart ───────────────────────────
    app_energy = sim.appliance_energy_wh
    labels = [k for k, v in app_energy.items() if v > 0]
    values = [v for v in app_energy.values() if v > 0]
    if not labels:
        labels, values = list(app_energy.keys()), [1]*len(app_energy)

    donut_colors = ["#0D9488", "#2DD4BF", "#F59E0B", "#22C55E", "#6366F1"]
    donut_fig = go.Figure(go.Pie(
        labels=labels, values=values,
        hole=0.55,
        marker={"colors": donut_colors[:len(labels)], "line": {"color": C["bg"], "width": 2}},
        textinfo="label+percent",
        textfont={"color": C["text"], "size": 11},
    ))
    donut_fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font={"color": C["text"], "family": "Inter, sans-serif"},
        margin={"l": 10, "r": 10, "t": 10, "b": 10},
        showlegend=False,
        annotations=[{
            "text": f"{reading.energy_wh:.2f}<br>Wh",
            "x": 0.5, "y": 0.5,
            "font_size": 13, "showarrow": False,
            "font_color": C["teal_lt"],
        }],
    )

    # ── Cumulative Chart ──────────────────────
    energies = [h["e"] for h in history]
    costs    = [h["c"] for h in history]

    cum_fig = make_subplots(specs=[[{"secondary_y": True}]])
    cum_fig.add_trace(go.Scatter(
        x=times, y=energies, name="Energy (Wh)",
        line={"color": C["green"], "width": 2},
        fill="tozeroy", fillcolor="rgba(34,197,94,0.12)",
    ), secondary_y=False)
    cum_fig.add_trace(go.Scatter(
        x=times, y=costs, name="Cost (₹)",
        line={"color": C["amber"], "width": 1.5},
    ), secondary_y=True)

    _chart_layout(cum_fig)
    cum_fig.update_yaxes(title_text="Energy (Wh)", secondary_y=False,
                         color=C["muted"], gridcolor=C["border"])
    cum_fig.update_yaxes(title_text="Cost (₹)", secondary_y=True,
                         color=C["amber"], gridcolor="rgba(0,0,0,0)")

    # ── Live Table ────────────────────────────
    recent = history[-10:]
    table_rows = []
    for row in reversed(recent):
        alert = row.get("alert", "")
        if "OVERLOAD" in alert:
            a_color = C["red"]
        elif "HIGH" in alert:
            a_color = C["amber"]
        else:
            a_color = C["green"]

        table_rows.append(html.Tr([
            html.Td(row["ts"], style=_td()),
            html.Td(f"{row['v']:.1f}", style=_td()),
            html.Td(f"{row['i']:.3f}", style=_td()),
            html.Td(f"{row['p']:.1f}", style=_td()),
            html.Td(f"{row['e']:.4f}", style=_td()),
            html.Td(f"₹{row['c']:.4f}", style=_td()),
            html.Td(f"{row['pf']:.2f}", style=_td()),
            html.Td(
                "OVERLOAD" if "OVERLOAD" in alert else
                "HIGH" if "HIGH" in alert else
                "STANDBY" if "STANDBY" in alert else "NORMAL",
                style={**_td(), "color": a_color, "fontWeight": "700"}
            ),
        ]))

    th_style = {
        "padding": "8px 12px", "textAlign": "left",
        "color": C["muted"], "fontSize": "11px",
        "textTransform": "uppercase", "borderBottom": f"1px solid {C['border']}",
    }
    table = html.Table([
        html.Thead(html.Tr([
            html.Th("Timestamp", style=th_style),
            html.Th("V (V)", style=th_style),
            html.Th("I (A)", style=th_style),
            html.Th("P (W)", style=th_style),
            html.Th("Energy (Wh)", style=th_style),
            html.Th("Cost", style=th_style),
            html.Th("PF", style=th_style),
            html.Th("Status", style=th_style),
        ])),
        html.Tbody(table_rows),
    ], style={"width": "100%", "borderCollapse": "collapse", "fontSize": "12px"})

    return (
        history, clock, banner,
        mv, mi, mp, me, mc, mpf,
        scenario_div,
        rt_fig, donut_fig, cum_fig,
        table,
    )


def _chart_layout(fig):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": C["text"], "family": "Inter, sans-serif", "size": 11},
        margin={"l": 50, "r": 50, "t": 10, "b": 30},
        legend={"bgcolor": "rgba(0,0,0,0)", "font": {"size": 11}},
        xaxis={
            "gridcolor": C["border"], "color": C["muted"],
            "showgrid": False, "tickfont": {"size": 10},
        },
    )


def _td():
    return {
        "padding": "7px 12px",
        "borderBottom": f"1px solid {C['border']}",
        "color": C["text"],
        "fontFamily": "monospace",
        "fontSize": "12px",
    }


if __name__ == "__main__":
    app.run(debug=False, port=8050)
