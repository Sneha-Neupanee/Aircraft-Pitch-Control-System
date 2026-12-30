import math

import plotly.graph_objects as go

INK = "#0F172A"
MUTED = "#64748B"
PANEL = "#FFFFFF"
AMBER = "#C2410C"
CYAN = "#0369A1"
GREEN = "#15803D"


def build_aircraft_figure(elevator_deg=0.0, pitch_deg=0.0, zoom_pitch_deg=None):
    """Side-view schematic, rotated by pitch_deg about the figure centre."""
    fig = go.Figure()
    theta = math.radians(pitch_deg)

    def rot(x, y):
        return (x * math.cos(theta) - y * math.sin(theta),
                x * math.sin(theta) + y * math.cos(theta))

    def draw(points, name, color, fill=None, width=2, dash=None):
        xs, ys = zip(*(rot(x, y) for x, y in points))
        fig.add_trace(go.Scatter(
            x=xs, y=ys, mode="lines", name=name,
            fill="toself" if fill else None, fillcolor=fill,
            line=dict(color=color, width=width, dash=dash),
            hoverinfo="skip",
        ))

    def box(x0, x1, h, name, color):
        draw([(x0, -h), (x1, -h), (x1, h), (x0, h), (x0, -h)],
             name, "#1E293B", color, 1.5)

    # Fixed horizon reference (does not rotate)
    fig.add_shape(type="line", x0=-6, x1=6, y0=0, y1=0, layer="below",
                  line=dict(color=MUTED, width=1, dash="dash"))

    # Body axis
    draw([(5.2, 0), (5.8, 0)], "Body axis", AMBER, width=2, dash="dot")

    # Vertical stabilizer
    draw([(-4.6, 0.2), (-4.45, 1.9), (-3.85, 1.9), (-2.7, 0.35), (-4.6, 0.2)],
         "Vertical stabilizer", "#1E3A5F", "#7A9CC0")

    # Fuselage
    draw([(-5, 0.15), (-3.2, 0.5), (-1, 0.62), (2.8, 0.62), (3.7, 0.55),
          (4.5, 0.3), (5.1, 0), (4.7, -0.3), (3.6, -0.52), (-1, -0.58),
          (-3.2, -0.3), (-5, 0), (-5, 0.15)],
         "Fuselage", "#1E3A5F", "#C5D3E3")

    # Cockpit window
    draw([(3.55, 0.45), (4.0, 0.4), (4.4, 0.23), (3.65, 0.23), (3.55, 0.45)],
         "Cockpit", CYAN, "#7DD3FC")

    # Wing (side view)
    draw([(1.5, -0.2), (-0.9, -0.95), (-1.5, -0.95), (-0.3, -0.2), (1.5, -0.2)],
         "Wing", "#1E3A5F", "#8AA9CA")

    # Horizontal stabilizer (fixed part, ends at the hinge)
    hx, hy = -4.55, 0.08
    draw([(hx, hy + 0.11), (-3.5, hy + 0.05), (hx, hy - 0.11), (hx, hy + 0.11)],
         "Horizontal stabilizer", "#1E3A5F", "#8AA9CA")

    # Elevator: rotates around its hinge
    d = math.radians(elevator_deg)
    tip = (hx - 0.95 * math.cos(d), hy + 0.95 * math.sin(d))
    nx, ny = 0.11 * math.sin(d), 0.11 * math.cos(d)
    draw([(hx + nx, hy + ny), tip, (hx - nx, hy - ny), (hx + nx, hy + ny)],
         "Elevator", AMBER, AMBER)

    # Schematic signal path: sensor -> flight controller -> actuator
    draw([(1.3, 0), (-0.5, 0)], "Sensor signal", GREEN, dash="dot")
    draw([(-1.9, 0), (-3.3, 0)], "Actuator command", AMBER, dash="dot")
    draw([(-3.9, 0.02), (hx, hy)], "Actuator linkage", AMBER)

    box(-1.9, -0.5, 0.3, "Flight controller", "#1D6FB8")
    box(-3.9, -3.3, 0.2, "Elevator actuator", "#EA580C")

    # Sensor
    sx, sy = rot(1.3, 0)
    fig.add_trace(go.Scatter(
        x=[sx], y=[sy], mode="markers", name="Aircraft sensor",
        marker=dict(size=16, color=GREEN, symbol="diamond",
                    line=dict(color=INK, width=1.5)),
        hoverinfo="skip",
    ))

    # Labels: anchors rotate with the aircraft, text stays upright
    for text, point, ax, ay, color in [
        ("Sensor", (1.3, 0.15), 20, -55, GREEN),
        ("Flight controller", (-1.2, 0.3), -10, -80, CYAN),
        ("Elevator", tip, -5, 50, AMBER),
        ("Actuator", (-3.6, -0.2), 30, 75, AMBER),
    ]:
        x, y = rot(*point)
        fig.add_annotation(
            x=x, y=y, ax=ax, ay=ay, text=text, showarrow=True,
            arrowhead=0, arrowwidth=1, arrowcolor=color,
            font=dict(size=13, color=INK), bgcolor=PANEL,
            bordercolor=color, borderpad=4,
        )

    # Zoom to the space needed up to the largest pitch angle, so the
    # aircraft is big, centred, unclipped and keeps one size during replay
    peak = abs(pitch_deg if zoom_pitch_deg is None else zoom_pitch_deg)
    half_height = 1.4 + max(
        5.8 * math.sin(a) + 1.9 * math.cos(a)
        for a in (math.radians(min(peak, 90) * k / 20) for k in range(21))
    )
    axis = dict(visible=False, autorange=False,
                fixedrange=True, constrain="domain")
    fig.update_layout(
        xaxis=dict(axis, range=[-6.3, 6.3]),
        yaxis=dict(axis, range=[-half_height, half_height],
                   scaleanchor="x", scaleratio=1),
        height=500,
        hovermode=False,
        template="plotly_white",
        title=dict(text="Aircraft attitude", x=0.02, y=0.97,
                   font=dict(size=18, color=INK)),
        showlegend=False,
        margin=dict(l=8, r=8, t=48, b=12),
        paper_bgcolor=PANEL,
        plot_bgcolor=PANEL,
    )
    return fig