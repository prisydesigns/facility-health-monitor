import numpy as np
import pandas as pd
import streamlit as st


st.set_page_config(page_title="Facility Health Monitor", layout="wide")

st.title("Facility Health Monitor")
st.write(
    "A learning demo that creates synthetic equipment sensor readings "
    "and flags unusual changes for human review."
)
st.caption(
    "All readings are fictional. This is not an operational safety system."
)


@st.cache_data
def create_sensor_data():
    # A fixed seed makes the demo repeatable.
    # The same code will generate the same fictional data each time.
    rng = np.random.default_rng(seed=42)

    # Create one timestamp every 10 minutes for seven days.
    timestamps = pd.date_range(
        start="2026-01-01",
        periods=7 * 24 * 6,
        freq="10min",
    )

    # Each sensor has a typical value and a small amount of random variation.
    sensor_settings = {
        "Pressure (bar)": {"center": 50, "noise": 0.8},
        "Temperature (°C)": {"center": 70, "noise": 1.2},
        "Flow (m³/h)": {"center": 120, "noise": 2.0},
        "Vibration (mm/s)": {"center": 4, "noise": 0.25},
    }

    data = {"timestamp": timestamps}

    # Create a separate series of readings for each sensor.
    for sensor_name, settings in sensor_settings.items():
        readings = rng.normal(
            loc=settings["center"],
            scale=settings["noise"],
            size=len(timestamps),
        )
        data[sensor_name] = readings

    df = pd.DataFrame(data)

    # Add two artificial abnormal periods to demonstrate the detector.
    # These are made-up events, not real incidents.
    pressure_start = len(df) * 70 // 100
    df.loc[
        pressure_start : pressure_start + 11,
        "Pressure (bar)",
    ] += 5

    vibration_start = len(df) * 45 // 100
    df.loc[
        vibration_start : vibration_start + 8,
        "Vibration (mm/s)",
    ] += 1.8

    return df


def add_anomaly_flags(df, sensor_name):
    # At 10-minute intervals, 36 readings represent six hours.
    # shift(1) means the current reading is excluded from its baseline.
    recent_values = df[sensor_name].shift(1).rolling(
        window=36,
        min_periods=12,
    )

    baseline_mean = recent_values.mean()
    baseline_std = recent_values.std()

    # How many standard deviations is each reading from its recent mean?
    z_score = (df[sensor_name] - baseline_mean) / baseline_std

    result = df.copy()
    result["baseline"] = baseline_mean
    result["z_score"] = z_score
    result["is_alert"] = z_score.abs() > 3.5

    return result


df = create_sensor_data()

sensor_name = st.selectbox(
    "Choose a sensor",
    [
        "Pressure (bar)",
        "Temperature (°C)",
        "Flow (m³/h)",
        "Vibration (mm/s)",
    ],
)

results = add_anomaly_flags(df, sensor_name)
alerts = results[results["is_alert"]].copy()

st.subheader(f"{sensor_name} over time")
st.line_chart(
    results.set_index("timestamp")[[sensor_name, "baseline"]]
)

st.subheader("Flagged readings")
st.write(
    "A reading is flagged when it is more than 3.5 standard deviations "
    "from the previous six hours of readings."
)

if alerts.empty:
    st.info("No readings were flagged for this sensor.")
else:
    st.metric("Flagged readings", len(alerts))
    st.dataframe(
        alerts[["timestamp", sensor_name, "baseline", "z_score"]],
        use_container_width=True,
    )