"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben."""

import numpy as np
import plotly.graph_objects as go

import nbd_algorithm as A
import nbd_constants as C
from nbd_scenario import circle_layout


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height=340):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=-0.28), plot_bgcolor="rgba(0,0,0,0)")
    return lock_axes(fig)


def build_network(adj, u, violations):
    """Das Netz auf einem Kreis: Farbe und Größe nach dem Nutzen je Betrieb; Verbindungen, die jemand gern kappt, rot gestrichelt; Paare, die sich gern verbinden würden, orange gepunktet."""
    n = len(adj)
    pos = circle_layout(n)
    fig = go.Figure()
    ex, ey = [], []
    for i in range(n):
        for j in range(i + 1, n):
            if adj[i, j] > 0:
                ex += [pos[i, 0], pos[j, 0], None]
                ey += [pos[i, 1], pos[j, 1], None]
    fig.add_trace(go.Scatter(x=ex, y=ey, mode="lines", line=dict(color=C.COLOR_EDGE, width=3), hoverinfo="skip", name="Verbindung"))
    for kind, color, dash, name in (("kappt", C.COLOR_BAD, "dash", "wird gern gekappt"), ("verbindet", C.COLOR_LINE2, "dot", "würde sich verbinden")):
        xs, ys = [], []
        for k, i, j in violations:
            if k == kind:
                xs += [pos[i, 0], pos[j, 0], None]
                ys += [pos[i, 1], pos[j, 1], None]
        if xs:
            fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=color, width=4, dash=dash), hoverinfo="skip", name=name))
    lo, hi = float(np.min(u)), float(np.max(u))
    size = [24 + 16 * (float(v) - lo) / (hi - lo) if hi > lo else 30 for v in u]
    fig.add_trace(go.Scatter(
        x=pos[:, 0], y=pos[:, 1], mode="markers+text", text=[str(i + 1) for i in range(n)], textposition="middle center", showlegend=False,
        marker=dict(size=size, color=[float(v) for v in u], colorscale="Teal", showscale=False, line=dict(color="rgba(0,0,0,0.3)", width=1)),
        customdata=[float(v) for v in u], hovertemplate="Betrieb %{text}<br>Nutzen %{customdata:.3f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=[-1.25, 1.25], y=[-1.2, 1.2], mode="markers", marker=dict(size=1, opacity=0), hoverinfo="skip", showlegend=False))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False, scaleanchor="x", scaleratio=1)
    fig.update_layout(height=520, margin=dict(l=0, r=0, t=30, b=0), legend=dict(orientation="h", y=1.0, yanchor="bottom", x=0.5, xanchor="center"), plot_bgcolor="rgba(0,0,0,0)")
    return lock_axes(fig)


CATEGORY_LABELS = ("effizient und stabil", "stabil, aber nicht effizient", "nicht effizient, bestes stabiles Netz leer", "leeres Netz ist effizient")
CATEGORY_COLORS = ("#2F6B65", "#e08a2c", "#c0392b", "#9aa0a6")


def cell_category(cell: dict) -> int:
    """0 = effizient und stabil, 1 = Lücke mit nichtleerem stabilem Netz, 2 = Lücke, bestes stabiles Netz leer, 3 = das leere Netz ist effizient."""
    if cell["w_eff"] <= 1e-9:
        return 3
    if cell["w_best"] is not None and cell["w_best"] >= cell["w_eff"] - 1e-9:
        return 0
    if cell["w_best"] is None or cell["w_best"] <= 1e-9:
        return 2
    return 1


def build_landscape(cells, deltas, costs, n, current):
    """Raster über (Kosten c, Abklingen δ): Farbe nach `cell_category`; die Schwellen von Jackson und Wolinsky als Linien; der gewählte Punkt als Stern."""
    z = np.array([[cell_category(cells[a * len(costs) + b]) for b in range(len(costs))] for a in range(len(deltas))], dtype=float)
    fig = go.Figure(go.Heatmap(x=list(costs), y=list(deltas), z=z, zmin=-0.5, zmax=3.5, colorscale=[[0.0, CATEGORY_COLORS[0]], [0.25, CATEGORY_COLORS[0]], [0.25, CATEGORY_COLORS[1]], [0.5, CATEGORY_COLORS[1]],
                                                                                                    [0.5, CATEGORY_COLORS[2]], [0.75, CATEGORY_COLORS[2]], [0.75, CATEGORY_COLORS[3]], [1.0, CATEGORY_COLORS[3]]],
                               showscale=False, hovertemplate="c = %{x:.2f}, δ = %{y:.2f}<extra></extra>"))
    grid = np.linspace(min(deltas), max(deltas), 40)
    for idx, (label, dash) in enumerate((("c = δ − δ²", "solid"), ("c = δ", "dash"), (f"c = δ + (n−2)δ²/2", "dot"))):
        fig.add_trace(go.Scatter(x=[A.thresholds(n, d)[idx] for d in grid], y=list(grid), mode="lines", line=dict(color="rgba(255,255,255,0.9)", width=2, dash=dash), name=label, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=[current[0]], y=[current[1]], mode="markers", marker=dict(symbol="star", size=16, color="white", line=dict(color="black", width=1.5)), name="gewählt"))
    for k, (label, color) in enumerate(zip(CATEGORY_LABELS, CATEGORY_COLORS)):
        fig.add_trace(go.Scatter(x=[None], y=[None], mode="markers", marker=dict(size=10, color=color, symbol="square"), name=label))
    fig.update_xaxes(title_text="Kosten c je Verbindung", range=[min(costs), max(costs)])
    fig.update_yaxes(title_text="Abklingen δ", range=[min(deltas), max(deltas)])
    fig.update_layout(legend=dict(orientation="h", y=-0.3, font=dict(size=11)))
    return _base(fig, 470)


def build_dynamics(res):
    """Zahl der Läufe je erreichter Gestalt."""
    shapes = list(res["shapes"])
    fig = go.Figure(go.Bar(x=shapes, y=[res["shapes"][s] for s in shapes], marker_color=C.COLOR_NODE, hovertemplate="%{x}: %{y} Läufe<extra></extra>"))
    fig.update_xaxes(type="category")
    fig.update_yaxes(title_text=f"Läufe (von {res['done']})")
    return _base(fig, 280)


def build_fragility(rows, shocks=C.PAY_SHOCKS):
    """Ausfallanteil der Standardgestalten als Zahlungsnetz über die Schockstärke (gruppierte Balken)."""
    fig = go.Figure()
    colors = {"Stern": "#2F6B65", "Pfad": "#4c78a8", "Kreis": "#c0392b", "vollständig": "#7a6aa8"}
    for r in rows:
        fig.add_trace(go.Bar(x=[f"s = {s:g}".replace(".", ",") for s in shocks], y=r["values"], name=r["shape"], marker_color=colors[r["shape"]],
                             hovertemplate=r["shape"] + ": %{y:.1f} %<extra></extra>"))
    fig.update_layout(barmode="group")
    fig.update_yaxes(title_text="ausgefallene Firmen (%)", range=[0, 102])
    return _base(fig, 340)
