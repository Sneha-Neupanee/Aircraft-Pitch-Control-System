import sys
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent / "src"))

from control_system.aircraft import Aircraft
from control_system.performance import calculate_performance
from control_system.simulation import (
    simulate_elevator_response,
    simulate_pitch_control,
    simulate_lqr_pitch_control,
)
from control_system.stability import analyze_aircraft_stability
from control_system.state_space import (
    analyze_control_properties,
    build_aircraft_state_space,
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

    mode = c1.selectbox(
        "Control mode", ["Manual", "Automatic (PID)", "Automatic (LQR)"]
    )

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
    controller_sim = (
        simulate_pitch_control
        if mode == "Automatic (PID)"
        else simulate_lqr_pitch_control
    )
    results = controller_sim(target_pitch_deg=target_pitch, **gust)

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

# Each entry is (label, metrics). The baseline is the same controller run with no gust.
performance = []
baseline_pitch = None

if mode != "Manual":
    has_gust = any(disturbance)
    disturbed = calculate_performance(time=time, response=pitch, target=target_pitch)

    if has_gust:
        baseline = controller_sim(
            target_pitch_deg=target_pitch, **{**gust, "gust_moment": 0.0}
        )
        baseline_pitch = list(baseline["pitch_angle"])
        performance = [
            (
                "Undisturbed (no gust)",
                calculate_performance(
                    time=time, response=baseline_pitch, target=target_pitch
                ),
            ),
            (f"Disturbed ({gust_moment:+.0f} Nm gust)", disturbed),
        ]
    else:
        performance = [("Undisturbed (no gust)", disturbed)]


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


def seconds(value, missing):
    return f"{value:.2f} s" if value is not None else missing


if performance:
    st.subheader("Control System Performance")

    for label, metrics in performance:
        st.markdown(f"**{label}**")
        p1, p2, p3, p4 = st.columns(4)
        p1.metric("Rise time", seconds(metrics["rise_time"], "N/A"))
        p2.metric("Overshoot", f"{metrics['overshoot']:.2f}%")
        p3.metric("Settling time", seconds(metrics["settling_time"], "Not settled"))
        p4.metric("Steady-state error", f"{metrics['steady_state_error']:.2f}°")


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
    pitch_fig = response_chart(
        pitch, "Pitch angle vs. time", "Degrees", BLUE, reference=target_pitch
    )
    if baseline_pitch is not None:
        pitch_fig.add_trace(
            go.Scatter(
                x=time,
                y=baseline_pitch,
                mode="lines",
                line=dict(color="#64748B", width=2, dash="dot"),
                name="No gust",
            )
        )
        pitch_fig.data[0].name = "With gust"
        pitch_fig.data[1].showlegend = False
        pitch_fig.update_layout(
            showlegend=True,
            legend=dict(orientation="h", x=1, xanchor="right", y=1.12),
        )
    show(pitch_fig, "pitch")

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


# ---------- PID vs LQR comparison ----------

if mode != "Manual":
    controllers = {
        "PID": (simulate_pitch_control, BLUE),
        "LQR": (simulate_lqr_pitch_control, GREEN),
    }
    runs = {
        name: run(target_pitch_deg=target_pitch, **gust)
        for name, (run, _) in controllers.items()
    }

    st.divider()
    st.subheader("PID vs LQR: Controller Performance")
    st.caption(
        f"Both controllers use the same {target_pitch:.1f}° target, "
        "aircraft model, simulation duration and wind disturbance."
    )

    def comparison_chart(result_key, title, unit, height):
        fig = go.Figure()
        for name, (_, color) in controllers.items():
            fig.add_trace(
                go.Scatter(
                    x=time,
                    y=list(runs[name][result_key]),
                    mode="lines",
                    name=name,
                    line=dict(color=color, width=3),
                )
            )
        fig.update_layout(
            template="plotly_white",
            title=title,
            height=height,
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(color=INK),
            xaxis=dict(title="Time (s)", gridcolor=GRID),
            yaxis=dict(title=unit, gridcolor=GRID),
            legend=dict(orientation="h", x=1, xanchor="right", y=1.12),
            margin=dict(l=70, r=25, t=65, b=60),
        )
        return fig

    comparison_fig = comparison_chart(
        "pitch_angle", "Pitch Response: PID vs LQR", "Pitch angle (degrees)", 400
    )
    comparison_fig.add_hline(
        y=target_pitch,
        line_dash="dash",
        line_color="#DC2626",
        annotation_text="Target pitch",
    )
    show(comparison_fig, "pid_lqr_pitch_comparison")

    show(
        comparison_chart(
            "elevator_deflection",
            "Actual Elevator Deflection: PID vs LQR",
            "Elevator deflection (degrees)",
            360,
        ),
        "pid_lqr_elevator_comparison",
    )

    # Performance metrics: no-gust baseline first, then with the gust
    cases = [("Undisturbed (no gust)", 0.0)]
    if any(disturbance):
        cases.append((f"Disturbed ({gust_moment:+.0f} Nm gust)", gust_moment))

    for label, moment in cases:
        st.markdown(f"**Performance metrics: {label}**")
        columns = st.columns(2, gap="large")

        for column, (name, (run, _)) in zip(columns, controllers.items()):
            response = (
                runs[name]
                if moment == gust_moment
                else run(
                    target_pitch_deg=target_pitch,
                    **{**gust, "gust_moment": moment},
                )
            )
            metrics = calculate_performance(
                time=time,
                response=list(response["pitch_angle"]),
                target=target_pitch,
            )

            with column:
                st.markdown(f"**{name} Controller**")
                a, b = st.columns(2)
                a.metric("Rise time", seconds(metrics["rise_time"], "N/A"))
                b.metric("Overshoot", f"{metrics['overshoot']:.2f}%")

                c, d = st.columns(2)
                c.metric(
                    "Settling time",
                    seconds(metrics["settling_time"], "Not settled"),
                )
                d.metric(
                    "Steady-state error",
                    f"{metrics['steady_state_error']:.2f}°",
                )


# ---------- Mode information ----------

if mode == "Manual":
    st.info(
        "Manual mode: You directly command the elevator. "
        "The aircraft responds without automatic correction."
    )
elif mode == "Automatic (PID)":
    st.info(
        f"Automatic PID mode: The controller attempts to "
        f"reach a target pitch of {target_pitch:.1f}°. "
        "The dashed red line shows the target."
    )
else:
    st.info(
        f"Automatic LQR mode: The controller uses pitch-angle "
        f"error and pitch rate to reach the target of "
        f"{target_pitch:.1f}°."
    )


# ---------- Stability analysis ----------

st.subheader("Aircraft Stability Analysis")

aircraft = Aircraft()
stability_results = analyze_aircraft_stability(aircraft.parameters)
poles = stability_results["poles"]

s1, s2 = st.columns(2, gap="large")

with s1:
    st.markdown("**State-space system matrix (A)**")
    st.code(str(stability_results["A_matrix"]), language="text")
    st.markdown(f"**Stability classification:** {stability_results['stability']}")

with s2:
    st.markdown("**System poles**")
    for index, pole in enumerate(poles, start=1):
        st.write(f"Pole {index}: {pole.real:.3f} {pole.imag:+.3f}j")

pole_fig = go.Figure(
    go.Scatter(
        x=[pole.real for pole in poles],
        y=[pole.imag for pole in poles],
        mode="markers+text",
        text=[f"λ{index}" for index in range(1, len(poles) + 1)],
        textposition="top center",
        marker=dict(size=13, color=BLUE, symbol="x"),
    )
)
pole_fig.add_hline(y=0, line_color="#94A3B8")
pole_fig.add_vline(x=0, line_color="#94A3B8")
pole_fig.update_layout(
    template="plotly_white",
    height=320,
    title="Open-loop pole map",
    paper_bgcolor="#FFFFFF",
    plot_bgcolor="#FFFFFF",
    xaxis_title="Real axis",
    yaxis_title="Imaginary axis",
    font=dict(color=INK),
    margin=dict(l=60, r=25, t=55, b=50),
)
show(pole_fig, "pole_diagram")


# ---------- State-space analysis ----------

st.subheader("State-Space Analysis")

state_space = build_aircraft_state_space(aircraft.parameters)
properties = analyze_control_properties(state_space)

m1, m2 = st.columns(2, gap="large")

with m1:
    st.markdown("A: System matrix")
    st.code(str(state_space["A"]), language="text")
    st.markdown("B: Input matrix")
    st.code(str(state_space["B"]), language="text")

with m2:
    st.markdown("C: Output matrix")
    st.code(str(state_space["C"]), language="text")
    st.markdown("D: Feedthrough matrix")
    st.code(str(state_space["D"]), language="text")

st.markdown("**Controllability and observability**")

q1, q2 = st.columns(2, gap="large")

with q1:
    st.markdown("Controllability matrix")
    st.code(str(properties["controllability_matrix"]), language="text")
    st.metric("Controllability rank", f"{properties['controllability_rank']} / 2")

    # A normal if/else: Streamlit must not treat this as a value to display
    if properties["is_controllable"]:
        st.success("Aircraft is controllable.")
    else:
        st.warning("Aircraft is not fully controllable.")

with q2:
    st.markdown("Observability matrix")
    st.code(str(properties["observability_matrix"]), language="text")
    st.metric("Observability rank", f"{properties['observability_rank']} / 2")

    if properties["is_observable"]:
        st.success("Aircraft is observable.")
    else:
        st.warning("Aircraft is not fully observable.")
