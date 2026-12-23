# EcoWorld AI evidence capture guide

Save screenshots and source evidence in the corresponding folders inside `Evidence/`.

## 01 - Initial Dataset
- Original `simulation/biomes.py` before ML development.
- Original API response from `/api/world`.
- Original dashboard before the ML forecast page was added.

## 02 - Refined Dataset
- `data/environmental_risk_dataset.csv`.
- `reports/dataset_profile.json`.
- Screenshot showing the dataset row count, columns, target distribution and missing-value summary.
- Screenshot of the dataset generation terminal output.

## 03 - Initial AI Prototype
- Original dashboard and Gemini AI Insights page before the supervised model was integrated.
- Original Gemini recommendation and Python validation flow.

## 04 - Development Improvements
- Screenshot of the new ML Forecast navigation page.
- Screenshot of all six next-month biome predictions.
- `ml/generate_dataset.py`, `ml/train_model.py` and `ml/predictor.py`.

## 05 - Testing Results
- Screenshot of `python -m unittest test_ml_model.py -v` showing all tests passing.
- Screenshot of `python test_decisions.py`.
- Screenshot of `python test_events.py`.
- `reports/model_metrics.json` and `reports/feature_importance.csv`.

## 06 - AI Model
- Screenshot of the model training results in the terminal.
- `data/models/condition_forecaster.joblib`.
- `reports/model_metrics.json`.
- `reports/feature_importance.csv`.

## 07 - Final Prototype
- Screenshots of Overview, Scenario Lab, AI Insights, ML Forecast and Data & Methods.
- Screenshot showing a successful forecast after changing the simulation with an event.

## 08 - Demonstration
- A 2-3 minute screen recording showing the simulation, a scenario event, the ML forecast, Gemini analysis and the final data/method explanation.

All generated training observations are synthetic outputs from the EcoWorld simulator. Do not describe them as real-world environmental measurements.
