"""Page 1 – Soil fertility class. Loads ONLY the soil model."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import joblib
import pandas as pd
import streamlit as st
import common as cfg

cfg.page_setup("Soil Fertility", "🌱")


@st.cache_resource(show_spinner="Loading soil fertility model…")
def load_soil_model():
    """Loaded once, then shared across reruns and sessions."""
    return joblib.load(cfg.SOIL_MODEL_PATH)


def validate(v: dict):
    """Return (errors, warnings). Errors block the prediction."""
    errors, warnings = [], []
    labels = {"ph": "pH", "nitrogen_kg_ha": "Nitrogen", "phosphorus_kg_ha": "Phosphorus",
              "potassium_kg_ha": "Potassium", "organic_carbon_pct": "Organic carbon"}
    for k, (lo, hi) in cfg.SOIL_RANGES.items():
        if not lo <= v[k] <= hi:
            errors.append(f"{labels[k]} = {v[k]} is outside the range this model was trained on ({lo}–{hi}).")
    if v["soil_type"] == "Sandy" and v["organic_carbon_pct"] > 2.5:
        warnings.append("Organic carbon above 2.5 % is unusual for sandy soil – please re-check the lab report.")
    if v["ph"] < 5.0 or v["ph"] > 8.5:
        warnings.append("Extreme pH: nutrients may be locked up even if their levels look good.")
    return errors, warnings


ADVICE = {
    "High": ("success", "Soil is in good condition. Maintain with crop rotation and balanced fertiliser; avoid over-application."),
    "Medium": ("warning", "Moderate fertility. Add organic matter/compost and apply fertiliser for the weakest nutrient; re-test next season."),
    "Low": ("error", "Low fertility. Apply compost or farmyard manure, correct pH if needed (lime for acidic, gypsum for alkaline) and use a recommended NPK dose."),
}

st.title("🌱 Soil Fertility Class")
st.write("Enter laboratory soil-test values to classify the field as **Low, Medium or High** fertility.")

c1, c2 = st.columns(2)
soil_type = c1.selectbox("Soil type", cfg.SOIL_TYPES, index=1)
ph = c2.number_input("Soil pH", 0.0, 14.0, 6.5, 0.1, help="Trained range 4.0–9.0")
n = c1.number_input("Nitrogen (kg/ha)", 0.0, 1000.0, 200.0, 5.0, help="Trained range 40–400")
p = c2.number_input("Phosphorus (kg/ha)", 0.0, 200.0, 25.0, 1.0, help="Trained range 3–60")
k = c1.number_input("Potassium (kg/ha)", 0.0, 1000.0, 190.0, 5.0, help="Trained range 40–400")
oc = c2.number_input("Organic carbon (%)", 0.0, 10.0, 1.2, 0.1, help="Trained range 0.2–3.0")

values = dict(soil_type=soil_type, ph=ph, nitrogen_kg_ha=n, phosphorus_kg_ha=p,
              potassium_kg_ha=k, organic_carbon_pct=oc)
errors, warnings = validate(values)
for e in errors:
    st.error(e)
for w in warnings:
    st.warning(w)

if st.button("Classify soil fertility", type="primary", disabled=bool(errors)):
    model = load_soil_model()                      # only this page's model
    X = pd.DataFrame([values])
    label = model.predict(X)[0]
    kind, text = ADVICE[label]
    getattr(st, kind)(f"**Predicted fertility: {label}**")
    st.write(text)
    proba = pd.Series(model.predict_proba(X)[0], index=model.classes_).reindex(["Low", "Medium", "High"])
    st.caption("Model confidence")
    st.bar_chart(proba)
    st.caption(f"Confidence in this class: {proba[label]:.0%}")
