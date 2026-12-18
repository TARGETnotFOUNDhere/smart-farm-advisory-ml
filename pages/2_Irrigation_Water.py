"""Page 2 – Irrigation water requirement. Loads ONLY the irrigation model."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import joblib
import pandas as pd
import streamlit as st
import common as cfg

cfg.page_setup("Irrigation Water", "💧")


@st.cache_resource(show_spinner="Loading irrigation model…")
def load_water_model():
    return joblib.load(cfg.WATER_MODEL_PATH)


def validate(v: dict, area: float):
    errors, warnings = [], []
    names = {"temperature_c": "Temperature", "humidity_pct": "Humidity",
             "rainfall_last_7d_mm": "Rainfall"}
    for k, (lo, hi) in cfg.WATER_RANGES.items():
        if not lo <= v[k] <= hi:
            errors.append(f"{names[k]} = {v[k]} is outside the trained range ({lo}–{hi}).")
    if not 0.1 <= area <= 500:
        errors.append("Field area must be between 0.1 and 500 hectares.")
    if v["rainfall_last_7d_mm"] > 60:
        warnings.append("Heavy rain last week – check drainage; irrigation may not be needed at all.")
    if v["growth_stage"] == "Sowing" and v["crop"] == "Rice":
        warnings.append("Rice fields are normally flooded at transplanting; this estimate is for the net weekly top-up only.")
    return errors, warnings


st.title("💧 Irrigation Water Requirement")
st.write("Estimate how much irrigation water a field needs **this week** after accounting for recent rain.")

c1, c2 = st.columns(2)
crop = c1.selectbox("Crop", cfg.CROPS)
stage = c2.selectbox("Growth stage", cfg.GROWTH_STAGES, index=1)
soil_type = c1.selectbox("Soil type", cfg.SOIL_TYPES, index=1)
area = c2.number_input("Field area (hectares)", 0.0, 1000.0, 2.0, 0.5, help="Allowed 0.1–500")
temp = c1.number_input("Average temperature (°C)", -10.0, 60.0, 28.0, 0.5, help="Trained range 8–42")
hum = c2.number_input("Relative humidity (%)", 0.0, 100.0, 60.0, 1.0, help="Trained range 15–95")
rain = c1.number_input("Rain in last 7 days (mm)", 0.0, 1000.0, 5.0, 1.0, help="Trained range 0–120")

values = dict(crop=crop, growth_stage=stage, soil_type=soil_type, temperature_c=temp,
              humidity_pct=hum, rainfall_last_7d_mm=rain)
errors, warnings = validate(values, area)
for e in errors:
    st.error(e)
for w in warnings:
    st.warning(w)

if st.button("Estimate water requirement", type="primary", disabled=bool(errors)):
    model = load_water_model()                     # only this page's model
    mm = max(float(model.predict(pd.DataFrame([values]))[0]), 0.0)
    litres = mm * area * 10_000                    # 1 mm over 1 ha = 10,000 L
    a, b, c = st.columns(3)
    a.metric("Water needed", f"{mm:.1f} mm/week")
    b.metric("Per day", f"{mm / 7:.1f} mm")
    c.metric("Total for field", f"{litres / 1000:,.0f} kL")
    if mm < 5:
        st.success("Little or no irrigation needed this week.")
    elif mm < 30:
        st.info("Light to moderate irrigation needed. Split into 1–2 sessions.")
    else:
        st.warning("High water demand. Split into 2–3 sessions and irrigate early morning or evening.")
    st.caption("1 kL = 1,000 litres. Estimate only; adjust for your irrigation method's efficiency.")
