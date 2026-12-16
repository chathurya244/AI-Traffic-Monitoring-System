
import streamlit as st
import cv2
import pandas as pd
import tempfile
import os
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SAMPLE_VIDEO = str(BASE_DIR / "traffic.mp4")
DEMO_VIDEO = BASE_DIR / "demo_processed.mp4"

st.set_page_config(
    page_title="Traffic AI",
    page_icon="🚦",
    layout="wide"
)

# ---------------- DASHBOARD DESIGN ----------------

st.markdown("""
<style>

.stApp {
    background: #080F1E;
}

[data-testid="stHeader"] {
    background: #080F1E;
}

[data-testid="stSidebar"] {
    background: #111B2E;
    border-right: 1px solid #26354D;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 1rem;
    max-width: 1600px;
}

.hero {
    background: linear-gradient(120deg,
        #132B49, #142038, #101827);
    border: 1px solid #29476B;
    border-radius: 18px;
    padding: 24px;
    margin-bottom: 20px;
}

.brand {
    color: #38BDF8;
    font-size: 15px;
    font-weight: 800;
    letter-spacing: 4px;
}

.hero-title {
    color: #F8FAFC;
    font-size: 27px;
    font-weight: 750;
    margin-top: 10px;
}

.hero-subtitle {
    color: #94A3B8;
    font-size: 13px;
    margin-top: 8px;
}

.metric-card {
    background: linear-gradient(135deg,
        #182840, #111B2E);
    border: 1px solid #2A3B54;
    border-radius: 14px;
    padding: 12px;
    min-height: 105px;
    margin-bottom: 10px;
}

.metric-label {
    color: #CBD5E1 !important;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1px;
}

.metric-value {
    font-size: 36px;
    font-weight: 800;
    margin: 6px 0;
}

.metric-line {
    height: 3px;
    border-radius: 5px;
    margin-top: 10px;
}

.stButton > button {
    background: linear-gradient(90deg,
        #2563EB, #0891B2);
    color: white !important;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    width: 100%;
    min-height: 44px;
}

.stDownloadButton > button {
    border: 1px solid #38BDF8;
    color: #38BDF8;
    border-radius: 10px;
    width: 100%;
}

.signal-card {
    background: #131E31;
    border: 1px solid #2A3B54;
    border-radius: 15px;
    padding: 18px;
    display: flex;
    align-items: center;
    justify-content: space-around;
}

.signal-body {
    background: #050A12;
    padding: 10px;
    border-radius: 16px;
    border: 2px solid #334155;
}

.signal-light {
    width: 34px;
    height: 34px;
    border-radius: 50%;
    margin: 7px;
}

.section-label {
    color: #38BDF8;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
    margin: 8px 0;
}

</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------

st.markdown("""
<div class="hero">
    <div class="brand">🚦 TRAFFIC AI</div>
    <div class="hero-title">
        AI Based Intelligent Traffic Monitoring
        and Management System
    </div>
    <div class="hero-subtitle">
        COMPUTER VISION &nbsp; • &nbsp;
        SMART TRAFFIC ANALYTICS &nbsp; • &nbsp;
        INTELLIGENT SIGNAL RECOMMENDATIONS
    </div>
</div>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------

st.sidebar.title("⚙ Control Center")

st.sidebar.caption("Configure traffic analysis")

source = st.sidebar.radio(
    "Video Source",
    ["Sample Traffic Video", "Upload Traffic Video"]
)

uploaded_file = None

if source == "Upload Traffic Video":
    uploaded_file = st.sidebar.file_uploader(
        "Choose Traffic Video",
        type=["mp4", "avi", "mov"]
    )

st.sidebar.divider()

confidence = st.sidebar.slider(
    "Detection Confidence",
    0.20, 0.90, 0.40, 0.05
)

line_position = st.sidebar.slider(
    "Counting Line Position",
    0.20, 0.85, 0.60, 0.05
)

mode = st.sidebar.radio(
    "Performance Mode",
    ["Accuracy", "Balanced", "Fast"],
    index=2
)

frame_skip = {
    "Accuracy": 1,
    "Balanced": 2,
    "Fast": 3
}[mode]

st.sidebar.caption(
    f"Processing every {frame_skip} frame(s)"
)

start = st.sidebar.button(
    "▶ START ANALYSIS",
    type="primary"
)

st.sidebar.divider()

st.sidebar.info(
    "YOLOv8 Detection Engine\n\n"
    "Ready for traffic analysis"
)

st.sidebar.caption(
    "Fast mode improves processing time "
    "but may reduce tracking accuracy."
)


# ---------------- METRIC CARDS ----------------

def metric_card(placeholder, label, value, color, icon):

    placeholder.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">
            {icon} &nbsp; {label}
        </div>
        <div class="metric-value"
             style="color:{color}">
            {value}
        </div>
        <div class="metric-line"
             style="background:{color}">
        </div>
    </div>
    """, unsafe_allow_html=True)



c1, c2, c3, c4, c5, c6 = st.columns(6)

total_metric = c1.empty()
car_metric = c2.empty()
bike_metric = c3.empty()
truck_metric = c4.empty()
bus_metric = c5.empty()
fps_metric = c6.empty()


def update_metrics(data, fps):

    counts = data.get("vehicle_counts", {})

    metric_card(
        total_metric,
        "TOTAL VEHICLES",
        data["total_vehicles"],
        "#38BDF8", "🚘"
    )

    metric_card(
        car_metric,
        "CARS",
        counts.get("Car", 0),
        "#4ADE80", "🚗"
    )

    metric_card(
        bike_metric,
        "MOTORCYCLES",
        counts.get("Motorcycle", 0),
        "#A78BFA", "🏍"
    )

    metric_card(
        truck_metric,
        "TRUCKS",
        counts.get("Truck", 0),
        "#F472B6", "🚚"
    )

    metric_card(
        bus_metric,
        "BUSES",
        counts.get("Bus", 0),
        "#FB923C", "🚌"
    )

    metric_card(
        fps_metric,
        "PROCESSING FPS",
        f"{fps:.1f}",
        "#FBBF24", "⚡"
    )


update_metrics({
    "total_vehicles": 0,
    "vehicle_counts": {
        "Car": 0,
        "Motorcycle": 0,
        "Truck": 0,
        "Bus": 0
    }
}, 0)


# ---------------- MAIN LAYOUT ----------------

left, right = st.columns([1.6, 1])

with left:

    st.markdown(
        '<div class="section-label">'
        '01 / TRAFFIC SURVEILLANCE</div>',
        unsafe_allow_html=True
    )

    video_placeholder = st.empty()

    if not start and st.session_state.get("processed_video"):
        video_placeholder.video(st.session_state.processed_video, format="video/mp4")
    elif not start and DEMO_VIDEO.is_file():
        video_placeholder.video(str(DEMO_VIDEO))
        st.caption("Preprocessed sample demo • Click START ANALYSIS to run live detection.")
    else:
        preview = cv2.VideoCapture(SAMPLE_VIDEO)
        ret, preview_frame = preview.read()
        preview.release()
        if ret:
            video_placeholder.image(cv2.cvtColor(preview_frame, cv2.COLOR_BGR2RGB), width="stretch")
        else:
            video_placeholder.info("Ready for video analysis")

    progress = st.progress(0)
    progress_text = st.empty()

    progress_text.caption(
        "Waiting to start analysis"
    )


with right:

    st.markdown(
        '<div class="section-label">'
        '02 / SMART TRAFFIC MANAGEMENT</div>',
        unsafe_allow_html=True
    )

    status_placeholder = st.empty()
    signal_placeholder = st.empty()
    alert_placeholder = st.empty()

    

# ---------------- SIGNAL VISUALIZATION ----------------

def update_signal(status, duration):

    colors = {
        "LOW": "#22C55E",
        "MODERATE": "#FBBF24",
        "HIGH": "#F87171",
        "READY": "#38BDF8"
    }

    color = colors.get(status, "#38BDF8")

    status_placeholder.markdown(f"""
    <div style="
        background:#131E31;
        border:1px solid {color};
        border-radius:10px;
        padding:12px;
        color:{color};
        font-weight:bold;
        margin-bottom:10px;">
        ● {status} TRAFFIC
    </div>
    """, unsafe_allow_html=True)

    green = "#22C55E" if duration else "#173A2A"

    signal_placeholder.markdown(f"""
<div class="signal-card">
<div class="signal-body">
<div class="signal-light" style="background:#4A2028;"></div>
<div class="signal-light" style="background:#4A3B19;"></div>
<div class="signal-light" style="background:{green}; box-shadow:0 0 15px {green};"></div>
</div>
<div style="text-align:center;">
<div style="color:#94A3B8;font-size:12px;">RECOMMENDED GREEN</div>
<div style="color:#4ADE80;font-size:48px;font-weight:800;">{duration}</div>
<div style="color:#CBD5E1;">SECONDS</div>
</div>
</div>
""", unsafe_allow_html=True)

    if status == "HIGH":
        alert_placeholder.error(
            "⚠ High traffic volume detected"
        )

    elif status == "MODERATE":
        alert_placeholder.warning(
            "Moderate traffic volume"
        )

    elif status == "LOW":
        alert_placeholder.success(
            "Normal traffic volume"
        )

    else:
        alert_placeholder.info(
            "Waiting for analysis"
        )


update_signal("READY", 0)


# ---------------- ANALYTICS ----------------

st.divider()

st.markdown(
    '<div class="section-label">'
    '03 / TRAFFIC INTELLIGENCE & ANALYTICS</div>',
    unsafe_allow_html=True
)

density_chart = st.empty()

st.markdown(
    '<div class="section-label">'
    '04 / ADVANCED TRAFFIC FLOW ANALYSIS</div>',
    unsafe_allow_html=True
)

a1, a2, a3, a4 = st.columns(4)

up_metric = a1.empty()
down_metric = a2.empty()
flow_metric = a3.empty()
weighted_metric = a4.empty()

direction_chart = st.empty()

recommendation_box = st.empty()


def update_advanced(data, timestamp):

    flow_rate = (
        data["total_vehicles"] * 60 / timestamp
        if timestamp >= 1 else 0
    )

    metric_card(
        up_metric,
        "UPWARD CROSSINGS",
        data["up_count"],
        "#38BDF8", "↑"
    )

    metric_card(
        down_metric,
        "DOWNWARD CROSSINGS",
        data["down_count"],
        "#A78BFA", "↓"
    )

    metric_card(
        flow_metric,
        "VEHICLES / MIN",
        f"{flow_rate:.1f}",
        "#4ADE80", "📈"
    )

    metric_card(
        weighted_metric,
        "WEIGHTED SCORE",
        data["weighted_density"],
        "#FBBF24", "🚦"
    )

    recommendation_box.info(
        "Traffic Management Recommendation: "
        + data["recommendation"]
    )


with st.expander("View Detailed Traffic Report"):
    table_placeholder = st.empty()


if "traffic_report" not in st.session_state:
    st.session_state.traffic_report = pd.DataFrame()


def update_charts(history, data, frame_number):

    import plotly.express as px

    df = pd.DataFrame(history)

    direction_df = pd.DataFrame({
        "Direction": ["Upward", "Downward"],
        "Vehicles": [
            data["up_count"],
            data["down_count"]
        ]
    })

    direction_fig = px.bar(
        direction_df,
        x="Vehicles",
        y="Direction",
        orientation="h",
        color="Direction",
        color_discrete_sequence=[
            "#38BDF8", "#A78BFA"
        ],
        template="plotly_dark",
        text="Vehicles"
    )

    direction_fig.update_layout(
        height=220,
        showlegend=False,
        paper_bgcolor="#080F1E",
        plot_bgcolor="#131E31",
        margin=dict(l=10, r=20, t=20, b=10)
    )

    direction_chart.plotly_chart(
        direction_fig,
        width="stretch",
        key=f"direction_{frame_number}"
    )


    trend = px.area(
        df,
        x="Time (seconds)",
        y="Active Vehicles",
        template="plotly_dark"
    )

    trend.update_traces(
        line_color="#38BDF8",
        fillcolor="rgba(56,189,248,0.18)"
    )

    trend.update_layout(
        paper_bgcolor="#080F1E",
        plot_bgcolor="#131E31",
        height=300,
        margin=dict(l=10, r=10, t=20, b=10),
        xaxis_title="Video Time (seconds)",
        yaxis_title="Visible Vehicles"
    )

    density_chart.plotly_chart(
        trend,
        width="stretch",
        key=f"trend_{frame_number}"
    )

    table_placeholder.dataframe(
        df.tail(10),
        width="stretch"
    )


# ---------------- VIDEO PROCESSING ----------------

if start:
    with st.spinner("Loading AI model... Please wait"):

     from traffic_engine import TrafficEngine

    cap = None
    temp_path = None
    history = []
    writer = None
    output_path = None
    export_error = None
    st.session_state.pop("processed_video", None)

    try:

        if source == "Upload Traffic Video":

            if uploaded_file is None:
                st.warning("Upload a video first.")
                st.stop()

            suffix = os.path.splitext(
                uploaded_file.name
            )[1]

            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=suffix
            ) as temp_file:

                temp_file.write(
                    uploaded_file.getbuffer()
                )

                temp_path = temp_file.name

            video_path = temp_path

        else:
            video_path = SAMPLE_VIDEO

        cap = cv2.VideoCapture(video_path)

        if not cap.isOpened():
            st.error("Unable to open video.")
            st.stop()

        with st.spinner("Initializing AI Traffic Engine..."):
            engine = TrafficEngine(
                model_path=str(BASE_DIR / "yolov8s.pt"),
                confidence=confidence,
                line_position=line_position
            )

        total_frames = int(
            cap.get(cv2.CAP_PROP_FRAME_COUNT)
        )

        video_fps = cap.get(cv2.CAP_PROP_FPS)

        if video_fps <= 0:
            video_fps = 30

        frame_number = 0
        processed = 0

        start_time = time.perf_counter()
        last_video_update = 0.0
        last_dashboard_update = 0.0
        last_chart_update = 0.0

        st.session_state.traffic_report = (
            pd.DataFrame()
        )

        while cap.isOpened():

            ret, frame = cap.read()

            if not ret:
                break

            frame_number += 1

            if (frame_number - 1) % frame_skip != 0:
                continue

            annotated, data = engine.process_frame(
                frame
            )

            processed += 1

            elapsed = time.perf_counter() - start_time

            fps = processed / max(elapsed, 0.001)

            timestamp = round(
                (frame_number - 1) / video_fps, 2
            )

            # Optimized video display

            h, w = annotated.shape[:2]

            if w > 800:

                annotated = cv2.resize(
                    annotated,
                    (800, int(h * 800 / w))
                )

            # Encode every analyzed frame at its original sampling rate.
            # Export failure must not interrupt detection or analytics.
            if export_error is None:
                try:
                    if writer is None:
                        import imageio_ffmpeg
                        fd, output_path = tempfile.mkstemp(suffix=".mp4")
                        os.close(fd)
                        out_h, out_w = annotated.shape[:2]
                        out_w -= out_w % 2
                        out_h -= out_h % 2
                        writer = imageio_ffmpeg.write_frames(
                            output_path, (out_w, out_h),
                            pix_fmt_in="bgr24", pix_fmt_out="yuv420p",
                            fps=video_fps / frame_skip, codec="libx264",
                            macro_block_size=2, ffmpeg_log_level="error",
                            output_params=["-preset", "ultrafast", "-crf", "23", "-movflags", "+faststart"]
                        )
                        writer.send(None)
                    export_frame = cv2.resize(annotated, (out_w, out_h))
                    writer.send(export_frame.tobytes())
                except Exception as exc:
                    export_error = str(exc)
                    if writer is not None:
                        try:
                            writer.close()
                        except Exception:
                            pass
                        writer = None

            now = time.perf_counter()
            if processed == 1 or now - last_video_update >= 0.15:
                ok, jpeg = cv2.imencode(
                    ".jpg", annotated, [cv2.IMWRITE_JPEG_QUALITY, 80]
                )
                if ok:
                    video_placeholder.image(
                        jpeg.tobytes(), width="stretch", output_format="JPEG"
                    )
                    last_video_update = now

            # Save analytics

            history.append({

                "Time (seconds)": timestamp,

                "Upward Crossings":
                    data["up_count"],

                "Downward Crossings":
                    data["down_count"],

                "Weighted Traffic Score":
                    data["weighted_density"],

                "Peak Traffic Score":
                    data["peak_density"],

                "Vehicles per Minute":
                    round(
                        data["total_vehicles"] * 60 / timestamp,
                        2
                    ) if timestamp >= 1 else 0,

                "Management Recommendation":
                    data["recommendation"],


                "Active Vehicles":
                    data["active_vehicles"],

                "Total Vehicles Crossed":
                    data["total_vehicles"],

                "Cars":
                    data["vehicle_counts"]["Car"],

                "Motorcycles":
                    data["vehicle_counts"]["Motorcycle"],

                "Buses":
                    data["vehicle_counts"]["Bus"],

                "Trucks":
                    data["vehicle_counts"]["Truck"],

                "Traffic Status":
                    data["traffic_status"],

                "Suggested Green Signal (sec)":
                    data["signal_time"],

                "Processing FPS":
                    round(fps, 2)
            })

            # Reduce unnecessary UI refresh

            if processed == 1 or now - last_dashboard_update >= 1.0:

                last_dashboard_update = now

                update_metrics(data, fps)
                update_advanced(data, timestamp)

                update_signal(
                    data["traffic_status"],
                    data["signal_time"]
                )

                if total_frames > 0:

                    completion = min(
                        frame_number / total_frames,
                        1.0
                    )

                    progress.progress(completion)

                    progress_text.caption(
                        f"Analysis progress: "
                        f"{completion * 100:.1f}%"
                    )

            # Update charts less frequently

            if processed == 1 or now - last_chart_update >= 3.0:

                last_chart_update = now

                update_charts(
                    history, data, processed
                )

        if history:

            if writer is not None:
                try:
                    writer.close()
                    writer = None
                    video_bytes = Path(output_path).read_bytes()
                    if not video_bytes:
                        raise RuntimeError("Empty video export")
                    st.session_state.processed_video = video_bytes
                    video_placeholder.video(video_bytes, format="video/mp4")
                except Exception as exc:
                    export_error = str(exc)
            if export_error is not None:
                st.warning("Processed video export unavailable: " + export_error)

            update_metrics(data, fps)
            update_advanced(data, timestamp)

            update_signal(
                data["traffic_status"],
                data["signal_time"]
            )


            update_charts(
                history, data, "final"
            )

            st.session_state.traffic_report = (
                pd.DataFrame(history)
            )

            progress.progress(1.0)

            progress_text.caption(
                "Analysis completed • 100%"
            )

            st.success(
                "✓ Traffic analysis completed successfully"
            )

        else:
            st.warning("No frames processed.")

    except Exception as error:

        st.error(f"Analysis failed: {error}")

    finally:

        if writer is not None:
            try:
                writer.close()
            except Exception:
                pass
        if output_path and os.path.exists(output_path):
            os.remove(output_path)

        if cap is not None:
            cap.release()

        if history:

            st.session_state.traffic_report = (
                pd.DataFrame(history)
            )

        if temp_path and os.path.exists(temp_path):

            os.remove(temp_path)


# ---------------- REPORT DOWNLOAD ----------------

if st.session_state.get("processed_video"):
    st.download_button("⬇ DOWNLOAD PROCESSED VIDEO", data=st.session_state.processed_video, file_name="demo_processed.mp4", mime="video/mp4", on_click="ignore")

if not st.session_state.traffic_report.empty:

    csv_data = (
        st.session_state.traffic_report
        .to_csv(index=False)
        .encode("utf-8")
    )

    st.download_button(
        "⬇ DOWNLOAD TRAFFIC ANALYTICS REPORT",
        data=csv_data,
        file_name="traffic_analytics_report.csv",
        mime="text/csv",
        on_click="ignore"
    )


st.divider()

st.caption(
    "TRAFFIC AI | Intelligent Traffic Monitoring "
    "and Management System"
)

st.caption(
    "Prototype system: traffic status is estimated "
    "from visible vehicle counts. Signal timings "
    "are recommendations only."
)
