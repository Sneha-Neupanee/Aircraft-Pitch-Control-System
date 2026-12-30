import sys
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent / "src"))

from control_system.simulation import (
    simulate_elevator_response,
    simulate_pitch_control,
)
from control_system.visualization import build_aircraft_figure

INK, BLUE, GREEN, GRID = "#0F172A", "#0369A1", "#15803D", "#E2E8F0"
STATIC = {"staticPlot": True}

st.set_page_config(
    page_title="Aircraft Control Laboratory", page_icon="✈️", layout="wide"
)

st.markdown(
    """
<style>
.stApp, [data-testid="stHeader"] {
    background: #F1F5F9;
    color: #0F172A;
}
.stApp h1 {
    color: #0F172A;
    font-size: 1.6rem;
    padding: 0;
}
.block-container {
    padding: 3.5rem 2.5rem 3rem;
    max-width: 1300px;
}
[data-testid="stVerticalBlock"] {
    gap: 1.4rem;
}
[data-testid="stSlider"] *,
[data-testid="stWidgetLabel"] * {
    color: #0F172A !important;
}
.stApp * {
    transition: none !important;
    animation: none !important;
}
.tiles {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1rem;
}
.tile {
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 12px 18px;
    color: #334155;
    font-size: 0.9rem;
}
.tile b {
    display: block;
    color: #0F172A;
    font-size: 1.55rem;
    font-variant-numeric: tabular-nums;
}
@media (max-width: 640px) {
    .tiles {
        grid-template-columns: 1fr 1fr;
    }
}
</style>
""",
    unsafe_allow_html=True,
)


st.title("✈️ Aircraft Control Laboratory")


# ---------- Simulation controls ----------

with st.container(border=True):

    c1, c2, c3, c4 = st.columns(4, gap="large")

    mode = c1.selectbox("Control mode", ["Manual", "Automatic (PID)"])

    if mode == "Manual":
        elevator = c2.slider("Elevator deflection (degrees)", -20.0, 20.0, 0.0, 1.0)
        target_pitch = None

    else:
        target_pitch = c2.slider("Target pitch (degrees)", -15.0, 15.0, 10.0, 1.0)
        elevator = None

    duration = c3.slider("Simulation duration (seconds)", 2, 20, 10)

    selected = c4.slider(
        "Replay time (seconds)", 0.0, float(duration), float(duration), 0.1
    )


# ---------- Run simulation ----------

if mode == "Manual":

    results = simulate_elevator_response(
        elevator_deg=elevator, duration=float(duration)
    )

    elevator_history = [elevator] * len(results["time"])

else:

    results = simulate_pitch_control(
        target_pitch_deg=target_pitch, duration=float(duration)
    )

    elevator_history = results["elevator_command"]


time = list(results["time"])
pitch = list(results["pitch_angle"])
rate = list(results["pitch_rate"])

i = min(range(len(time)), key=lambda k: abs(time[k] - selected))

current_pitch = pitch[i]
current_rate = rate[i]
current_elevator = float(elevator_history[i])


# ---------- Telemetry ----------

readings = [
    (f"Pitch angle at {time[i]:.1f} s", f"{current_pitch:+.2f}°"),
    (f"Pitch rate at {time[i]:.1f} s", f"{current_rate:+.2f}°/s"),
    ("Elevator command", f"{current_elevator:+.2f}°"),
    ("Simulation duration", f"{duration} s"),
]

tiles = "".join(f'<div class="tile">{k}<b>{v}</b></div>' for k, v in readings)

st.markdown(f'<div class="tiles">{tiles}</div>', unsafe_allow_html=True)


# ---------- Response charts ----------


def response_chart(values, title, unit, color, reference=None):

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=time, y=values, mode="lines", line=dict(color=color, width=3), name=title
        )
    )

    fig.add_trace(
        go.Scatter(
            x=[time[i]],
            y=[values[i]],
            mode="markers",
            marker=dict(size=10, color=color),
            showlegend=False,
        )
    )

    if reference is not None:

        fig.add_hline(
            y=reference,
            line_dash="dash",
            line_color="#DC2626",
            annotation_text="Target pitch",
        )

    fig.update_layout(
        template="plotly_white",
        height=360,
        showlegend=False,
        title=dict(text=title, x=0.02, y=0.95, font=dict(size=15, color=INK)),
        font=dict(color=INK, size=12),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        margin=dict(l=70, r=25, t=60, b=60),
        xaxis=dict(title="Time (s)", gridcolor=GRID, zeroline=False),
        yaxis=dict(title=unit, gridcolor=GRID, zerolinecolor="#94A3B8"),
    )

    return fig


# ---------- Aircraft visualization ----------

st.plotly_chart(
    build_aircraft_figure(
        elevator_deg=current_elevator,
        pitch_deg=current_pitch,
        zoom_pitch_deg=max(map(abs, pitch)),
    ),
    width="stretch",
    key="aircraft",
    theme=None,
    config=STATIC,
)


# ---------- Graphs ----------

left, right = st.columns(2, gap="large")

with left:

    pitch_fig = response_chart(
        pitch, "Pitch angle vs. time", "Degrees", BLUE, reference=target_pitch
    )

    st.plotly_chart(pitch_fig, width="stretch", key="pitch", theme=None, config=STATIC)


with right:

    rate_fig = response_chart(rate, "Pitch rate vs. time", "Degrees/second", GREEN)

    st.plotly_chart(rate_fig, width="stretch", key="rate", theme=None, config=STATIC)


# ---------- Mode information ----------

if mode == "Manual":

    st.info(
        "Manual mode: You directly command the elevator. "
        "The aircraft responds without automatic correction."
    )

else:

    st.info(
        f"Automatic PID mode: The controller attempts to "
        f"reach a target pitch of {target_pitch:.1f}°. "
        "The dashed red line shows the target."
    )
