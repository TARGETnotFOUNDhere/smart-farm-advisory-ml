"""Shared constants for the Smart Farm Advisory project.

This module deliberately does NOT load any model. Each Streamlit page loads
only the model it needs (see the page files). The notebook imports the same
constants so that training data and app validation can never drift apart.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODEL_DIR = ROOT / "models"
DATA_DIR = ROOT / "data"

SOIL_MODEL_PATH = MODEL_DIR / "soil_fertility_classifier.joblib"
WATER_MODEL_PATH = MODEL_DIR / "irrigation_water_regressor.joblib"
LABOUR_MODEL_PATH = MODEL_DIR / "harvest_labour_regressor.joblib"
METRICS_PATH = MODEL_DIR / "metrics.json"

SOIL_CSV = DATA_DIR / "soil_fertility.csv"
WATER_CSV = DATA_DIR / "irrigation_water.csv"
LABOUR_CSV = DATA_DIR / "harvest_labour.csv"

# ---- categorical options -------------------------------------------------
SOIL_TYPES = ["Sandy", "Loam", "Clay", "Silt"]
CROPS = ["Wheat", "Rice", "Maize", "Cotton", "Sugarcane"]
GROWTH_STAGES = ["Sowing", "Vegetative", "Flowering", "Maturity"]
MECHANIZATION = ["None", "Partial", "Full"]
TERRAIN = ["Flat", "Sloping", "Hilly"]

# ---- ranges the models were trained on (used for input validation) --------
SOIL_RANGES = {
    "ph": (4.0, 9.0),
    "nitrogen_kg_ha": (40.0, 400.0),
    "phosphorus_kg_ha": (3.0, 60.0),
    "potassium_kg_ha": (40.0, 400.0),
    "organic_carbon_pct": (0.2, 3.0),
}
WATER_RANGES = {
    "temperature_c": (8.0, 42.0),
    "humidity_pct": (15.0, 95.0),
    "rainfall_last_7d_mm": (0.0, 120.0),
}
LABOUR_RANGES = {
    "area_ha": (0.5, 50.0),
    "harvest_window_days": (3, 21),
}
# expected yield (tonnes / hectare) trained per crop
YIELD_RANGE = {
    "Wheat": (2.0, 6.0),
    "Rice": (2.5, 7.0),
    "Maize": (3.0, 9.0),
    "Cotton": (1.5, 4.0),
    "Sugarcane": (50.0, 100.0),
}


def page_setup(title: str, icon: str = "🌾"):
    """Common Streamlit page config (streamlit imported lazily)."""
    import streamlit as st
    st.set_page_config(page_title=f"{title} | Smart Farm Advisory", page_icon=icon,
                       layout="centered")
