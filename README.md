# PulseGuard AI — Explainable Burnout & Workload Risk Predictor

**Hacksphere Final Project · Team Atom**  
Members: **Gurucharan V**, **Dhruv Joshi R**, **Gokul Karthik S**  
Track: **Artificial Intelligence & Machine Learning**

## Overview
PulseGuard AI predicts burnout probability for engineering and student teams using an L2-regularized Logistic Regression model trained with NumPy on calibrated workload telemetry. It provides real-time **What-If Simulation**, **additive log-odds feature attributions (SHAP-style)**, and **actionable intervention recommendations**.

## Project Structure
- `ml_engine.py` — Synthetic dataset generator, L2-regularized Logistic Regression trainer, holdout evaluation metrics (Accuracy, Precision, Recall, F1, ROC-AUC), and additive log-odds explainability.
- `server.py` — Lightweight Python HTTP server & JSON REST API (`/api/health`, `/api/model-metrics`, `/api/cohort`, `/api/analyze`).
- `static/` — Responsive HTML5/CSS3/JS dashboard with dark/light mode support, accessible sticky-header cohort table, and interactive What-If Simulator.
- `tests/test_ml_engine.py` — Unit tests for model metrics, inference bounds, and cohort predictions.

## Quick Start
```powershell
pip install -r requirements.txt
python -m unittest discover -s tests -v
python server.py
```
Then open `http://127.0.0.1:8765` in your browser.
