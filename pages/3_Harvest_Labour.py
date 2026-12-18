"""Page 3 – Harvest labour requirement. Loads ONLY the labour model."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import math
import joblib
import pandas as pd
import streamlit as st
import common as cfg

cfg.page_setup("Harvest Labour", "👩‍🌾")


@st.cache_resource(show_spinner="Loading labour model…")
def load_labour_model():
    return joblib.load(cfg.LABOUR_MODEL_PATH)


def validate(v: dict):
    errors, warnings = [], []
    lo, hi = cfg.LABOUR_RANGES["area_ha"]
    if not lo <= v["area_ha"] <= hi:
        errors.append(f"Area = {v['area_ha']} ha is outside the trained range ({lo}–{hi} ha).")
    lo, hi = cfg.LABOUR_RANGES["harvest_window_days"]
    if not lo <= v["harvest_window_days"] <= hi:
        errors.append(f"Harvest window = {v['harvest_window_days']} days is outside the trained range ({lo}–{hi} days).")
    ylo, yhi = cfg.YIELD_RANGE[v["crop"]]
    if not ylo <= v["expected_yield_t_ha"] <= yhi:
        errors.append(f"Expected yield for {v['crop']} should be {ylo}–{yhi} t/ha (you entered {v['expected_yield_t_ha']}).")
    if v["mechanization"] == "Full" and v["terrain"] == "Hilly":
        errors.append("Fully mechanised harvesting is not possible on hilly terrain – choose None or Partial.")
    if v["harvest_window_days"] <= 4:
        warnings.append("A very short harvest window needs many workers at once; consider staggering the harvest.")
    return errors, warnings


st.title("👩‍🌾 Harvest Labour Requirement")
st.write("Estimate the labour needed to harvest a field and how many workers to book.")

c1, c2 = st.columns(2)
crop = c1.selectbox("Crop", cfg.CROPS)
terrain = c2.selectbox("Terrain", cfg.TERRAIN)
mech = c1.selectbox("Mechanisation", cfg.MECHANIZATION, index=1, help="None = by hand, Full = combine/harvester")
area = c2.number_input("Area (hectares)", 0.0, 500.0, 5.0, 0.5, help="Trained range 0.5–50")
ylo, yhi = cfg.YIELD_RANGE[crop]
yld = c1.number_input("Expected yield (t/ha)", 0.0, 500.0, float(round((ylo + yhi) / 2, 1)), 0.5,
                      help=f"Typical for {crop}: {ylo}–{yhi}")
window = c2.number_input("Harvest window (days)", 0, 60, 7, 1, help="Trained range 3–21")

values = dict(crop=crop, terrain=terrain, mechanization=mech, area_ha=area,
              expected_yield_t_ha=yld, harvest_window_days=int(window))
errors, warnings = validate(values)
for e in errors:
    st.error(e)
for w in warnings:
    st.warning(w)

if st.button("Estimate labour", type="primary", disabled=bool(errors)):
    model = load_labour_model()                    # only this page's model
    days = max(float(model.predict(pd.DataFrame([values]))[0]), 0.0)
    workers = math.ceil(days / values["harvest_window_days"])
    a, b, c = st.columns(3)
    a.metric("Labour needed", f"{days:,.0f} person-days")
    b.metric("Workers to book", f"{workers:,}")
    c.metric("Person-days per ha", f"{days / area:,.1f}")
    st.caption(f"Workers = person-days ÷ {values['harvest_window_days']}-day harvest window, rounded up. "
               "Add ~10 % spare for absences and weather delays.")
    if workers > 200:
        st.warning("Large crew required – arrange transport, supervision and accommodation early.")
