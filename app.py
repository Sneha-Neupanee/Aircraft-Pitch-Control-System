import sys
from control_system.aircraft import Aircraft
from control_system.stability import analyze_aircraft_stability
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent / "src"))

from control_system.performance import calculate_performance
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
.stApp h3 {
    color: #0F172A;
    font-size: 1.2rem;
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
[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 12px 18px;
}
[data-testid="stMetric"] * {
    color: #0F172A !important;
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


# ---------- Wind disturbance controls ----------

with st.container(border=True):

    st.subheader("Wind disturbance")

    w1, w2, w3 = st.columns(3, gap="large")

    gust_moment = w1.slider("Gust moment (Nm)", -3000.0, 3000.0, 1000.0, 100.0)

    gust_start = w2.slider("Gust start (seconds)", 0.0, float(duration), 2.0, 0.5)

    gust_duration = w3.slider("Gust duration (seconds)", 0.5, 5.0, 1.0, 0.5)


# ---------- Run simulation ----------

gust = dict(
    duration=float(duration),
    gust_moment=gust_moment,
    gust_start=gust_start,
    gust_duration=gust_duration,
)

if mode == "Manual":
    results = simulate_elevator_response(elevator_deg=elevator, **gust)
else:
    results = simulate_pitch_control(target_pitch_deg=target_pitch, **gust)

elevator_history = results["elevator_deflection"]

time = list(results["time"])
pitch = list(results["pitch_angle"])
rate = list(results["pitch_rate"])
disturbance = list(results["disturbance_moment"])

i = min(range(len(time)), key=lambda k: abs(time[k] - selected))

current_pitch = pitch[i]
current_rate = rate[i]
current_elevator = float(elevator_history[i])
current_disturbance = disturbance[i]


# ---------- Performance analysis ----------

performance = None

if mode == "Automatic (PID)":

    performance = calculate_performance(
        time=time,
        response=pitch,
        target=target_pitch,
    )


# ---------- Telemetry ----------

readings = [
    (f"Pitch angle at {time[i]:.1f} s", f"{current_pitch:+.2f}°"),
    (f"Pitch rate at {time[i]:.1f} s", f"{current_rate:+.2f}°/s"),
    ("Actual elevator deflection", f"{current_elevator:+.2f}°"),
    ("Wind disturbance", f"{current_disturbance:+.0f} Nm"),
]

tiles = "".join(f'<div class="tile">{k}<b>{v}</b></div>' for k, v in readings)

st.markdown(f'<div class="tiles">{tiles}</div>', unsafe_allow_html=True)


# ---------- Performance metrics ----------

if performance is not None:

    st.subheader("Control System Performance")

    p1, p2, p3, p4 = st.columns(4)

    p1.metric(
        "Rise time",
        (
            f"{performance['rise_time']:.2f} s"
            if performance["rise_time"] is not None
            else "N/A"
        ),
    )

    p2.metric("Overshoot", f"{performance['overshoot']:.2f}%")

    p3.metric(
        "Settling time",
        (
            f"{performance['settling_time']:.2f} s"
            if performance["settling_time"] is not None
            else "Not settled"
        ),
    )

    p4.metric("Steady-state error", f"{performance['steady_state_error']:.2f}°")

# ---------- Stability analysis ----------

st.subheader("Aircraft Stability Analysis")

aircraft = Aircraft()

stability_results = analyze_aircraft_stability(aircraft.parameters)

poles = stability_results["poles"]
A_matrix = stability_results["A_matrix"]

s1, s2 = st.columns(2, gap="large")

with s1:

    st.markdown("**State-space system matrix (A)**")

    st.code(str(A_matrix), language="text")

    st.markdown(f"**Stability classification:** " f"{stability_results['stability']}")

with s2:

    st.markdown("**System poles**")

    for index, pole in enumerate(poles, start=1):
        st.write(f"Pole {index}: " f"{pole.real:.3f} {pole.imag:+.3f}j")


# ---------- Pole diagram ----------

pole_fig = go.Figure()

pole_fig.add_trace(
    go.Scatter(
        x=[pole.real for pole in poles],
        y=[pole.imag for pole in poles],
        mode="markers+text",
        text=[f"λ{index}" for index in range(1, len(poles) + 1)],
        textposition="top center",
        marker=dict(size=13, color="#0369A1"),
        name="Poles",
    )
)

pole_fig.add_hline(y=0, line_color="#94A3B8")
pole_fig.add_vline(x=0, line_color="#94A3B8")

pole_fig.update_layout(
    template="plotly_white",
    height=320,
    title="Open-loop Pole-Zero Map",
    paper_bgcolor="#FFFFFF",
    plot_bgcolor="#FFFFFF",
    xaxis_title="Real axis",
    yaxis_title="Imaginary axis",
    font=dict(color=INK),
    margin=dict(l=60, r=25, t=55, b=50),
)

st.plotly_chart(
    pole_fig,
    width="stretch",
    key="pole_diagram",
    theme=None,
    config=STATIC,
)
# ---------- Response charts ----------


def response_chart(values, title, unit, color, reference=None):

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=time,
            y=values,
            mode="lines",
            line=dict(color=color, width=3),
            name=title,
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


def show(fig, key):
    st.plotly_chart(fig, width="stretch", key=key, theme=None, config=STATIC)


# ---------- Aircraft visualization ----------

show(
    build_aircraft_figure(
        elevator_deg=current_elevator,
        pitch_deg=current_pitch,
        zoom_pitch_deg=max(map(abs, pitch)),
    ),
    "aircraft",
)


# ---------- Graphs ----------

left, right = st.columns(2, gap="large")

with left:
    show(
        response_chart(
            pitch,
            "Pitch angle vs. time",
            "Degrees",
            BLUE,
            reference=target_pitch,
        ),
        "pitch",
    )

with right:
    rate_fig = response_chart(rate, "Pitch rate vs. time", "Degrees/second", GREEN)
    show(rate_fig, "rate")


# ---------- Disturbance graph ----------

show(
    response_chart(
        disturbance,
        "Wind disturbance vs. time",
        "Disturbance moment (Nm)",
        "#D97706",
    ),
    "disturbance",
)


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
