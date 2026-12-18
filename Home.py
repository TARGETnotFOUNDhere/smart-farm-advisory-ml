"""Home page – overview only. It deliberately loads NO model."""
import json
import streamlit as st
import common as cfg

cfg.page_setup("Home", "🌾")

@st.cache_data
def read_metrics():
    """Reads a tiny JSON file (not a model) so Home can show model quality."""
    if cfg.METRICS_PATH.exists():
        return json.loads(cfg.METRICS_PATH.read_text())
    return {}

st.title("🌾 Smart Farm Advisory")
st.caption("Case Study 117 · Multi-page app with three saved models")
st.write(
    "A decision-support tool for farm advisory officers. Use the sidebar (or the links below) "
    "to open one of three pages. Each page asks for a few field details, checks them, "
    "and shows a prediction from its own trained model."
)

m = read_metrics()
pages = [
    ("pages/1_Soil_Fertility.py", "🌱 Soil Fertility", "soil",
     "Classifies soil as **Low / Medium / High** fertility from pH, N-P-K, organic carbon and soil type."),
    ("pages/2_Irrigation_Water.py", "💧 Irrigation Water", "water",
     "Estimates **weekly irrigation water (mm and litres)** from crop, growth stage, soil, weather and rain."),
    ("pages/3_Harvest_Labour.py", "👩‍🌾 Harvest Labour", "labour",
     "Estimates **harvest labour (person-days)** and workers needed from crop, area, yield, terrain and mechanisation."),
]
for path, label, key, desc in pages:
    with st.container(border=True):
        st.page_link(path, label=label)
        st.write(desc)
        if key in m:
            info = m[key]
            if "accuracy" in info:
                q = f"accuracy {info['accuracy']:.0%} on held-out test data"
            else:
                q = f"R² {info['R2']:.2f}, MAE {info['MAE']:.1f} on held-out test data"
            st.caption(f"Model file: `{info['file']}` · {info['algorithm']} · {q}")

st.subheader("How the app is built")
st.markdown(
    """
- **Three separate models**, one per question (a classifier and two regressors), each saved **with its preprocessing** as one Joblib file.
- **One page = one model.** A page loads only the model it needs, through `st.cache_resource`, the first time the page is opened. The Home page loads none.
- **Why:** faster start-up, lower memory use, a problem in one model file cannot break the other pages, and the cache means each model is read from disk only once.
- **Input validation on every page:** values outside the range the model was trained on, or impossible combinations, are blocked with a clear message before predicting.
"""
)
st.info("Models are trained on synthetic data, so results are indicative advice only. "
        "Confirm with local soil tests and field experience before acting.")
