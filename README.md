# Case Study 117 – Multi-Page Smart Farm Advisory App with Three Saved Models
Module IX – Neural Networks & Model Deployment Basics | CO5

## Run it
```bash
pip install -r requirements.txt
streamlit run Home.py
```
(Optional) re-train everything: open `notebook/ML_Case_Study_117_Training.ipynb` and *Run All* – it regenerates the three CSVs and the three model files.

## Structure
```
smart_farm_advisory/
├── Home.py                         # home page (loads NO model)
├── pages/
│   ├── 1_Soil_Fertility.py         # loads soil_fertility_classifier.joblib only
│   ├── 2_Irrigation_Water.py       # loads irrigation_water_regressor.joblib only
│   └── 3_Harvest_Labour.py         # loads harvest_labour_regressor.joblib only
├── models/                         # 3 saved pipelines (preprocessing + model) + metrics.json
├── data/                           # 3 synthetic CSVs, 400 rows each
├── notebook/ML_Case_Study_117_Training.ipynb
├── common.py                       # shared paths, categories and trained ranges
├── User_Guide.docx                 # one page for the extension officer
└── requirements.txt
```

## Requirement checklist
| Requirement | Where |
|---|---|
| Scikit-Learn: classifier for soil fertility | notebook §3 |
| Scikit-Learn: regressor for water requirement | notebook §4 |
| Scikit-Learn: regressor for labour person-days | notebook §5 |
| Joblib: each model **with its preprocessing** in a separate, clearly named file | `models/*.joblib` (sklearn `Pipeline`) |
| Streamlit: `pages` folder, one file per page | `pages/` |
| `st.cache_resource` loads each model once | `load_*_model()` in each page |
| Each page loads only the model it needs | Home loads none; each page loads one |
| Three synthetic datasets of ~400 records | `data/` (400 rows each) |
| Home page + three working pages | `Home.py`, `pages/` |
| Each page has its own input validation | `validate()` in each page |
| Short guide for an extension officer | `User_Guide.docx` |
| Proper justification | notebook §8 and Home page |

## Justification (summary)
* **Three models, not one:** different inputs, targets and task types (1 classification + 2 regression); independent to validate, retrain and replace.
* **Preprocessing inside the saved Pipeline:** identical scaling/encoding at train and predict time; the app sends raw inputs only.
* **Joblib, clear file names:** efficient for scikit-learn objects and self-explanatory.
* **One page = one model + `st.cache_resource`:** faster start-up, lower memory, fault isolation, and each model is read from disk once.
* **Algorithm chosen by 5-fold cross-validation** against a baseline for each task (see notebook).
* **Limitation:** data is synthetic; outputs are indicative only.
