# Social Media Performance Analyser Using Machine Learning

**Author:** Sneha Patwal (Enrollment No. 35715611623)  
**Supervisor:** Ms. Srishty Goswami  
**Institution:** Dr. Akhilesh Das Gupta Institute of Professional Studies  
**Programme:** B.Tech Minor Project — Artificial Intelligence & Machine Learning

---

## What This Project Does

A local, browser-based Streamlit application that takes one CSV of historical social-media post data and produces:

1. **Descriptive analytics** — KPIs and interactive Plotly charts showing which content types and posting times have performed best.
2. **Predictive analytics** — A machine-learning estimate of expected views *before* a post is published, using only pre-publication attributes.
3. **Decision support** — Statistics-based recommendation cards derived from the user's own data.

---

## Quick Start (Exam Setup)

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
streamlit run app.py
```
The browser opens automatically at `http://localhost:8501`. The bundled 1 024-row synthetic sample loads by default — no CSV upload needed.

### 3. Run the test suite
```bash
python3 -m pytest tests/ -v
```
Expected: **21 passed**.

---

## Project Structure

```
socialmedia_analyser/
├── app.py                        # Streamlit entry point (st.navigation routing)
├── requirements.txt              # Pinned dependencies
├── data/
│   ├── sample.csv                # Bundled synthetic dataset (1 024 rows, seed 42)
│   └── generate_sample.py        # Regenerates sample.csv if deleted
├── models/                       # Saved joblib pipelines + metadata.json
├── pages/
│   ├── 1_Dashboard.py            # KPIs, trend charts, date-range filter
│   ├── 2_Content_Analytics.py    # Content-type performance deep-dive
│   ├── 3_Time_Analytics.py       # Hour / weekday heatmap and rankings
│   ├── 4_ML_Model.py             # Train, evaluate, and inspect both models
│   ├── 5_Predict_Performance.py  # Pre-publication views prediction form
│   ├── 6_Recommendations.py      # Statistics-based recommendation cards
│   ├── 7_About_Project.py        # Project description and ML pipeline details
│   ├── 8_Caption_Hashtag_Optimizer.py
│   ├── 9_Viral_Post_Detector.py
│   ├── 10_Batch_Predict.py       # Upload a CSV and predict all rows at once
│   ├── 11_7Day_Planner.py        # Optimal posting schedule for the next 7 days
│   └── 12_Goal_Tracker.py        # Set a views target and track achievement rate
├── src/
│   ├── data.py                   # CSV loading and sample generation
│   ├── cleaning.py               # Schema validation, imputation, deduplication
│   ├── features.py               # Feature engineering + leakage assertion
│   ├── analytics.py              # KPI and chart aggregation functions
│   ├── model.py                  # Pipeline building, training, persistence
│   ├── predict.py                # Single-row inference and RF tree spread
│   ├── recommend.py              # Statistics-based recommendation functions
│   ├── export.py                 # CSV / Excel download helpers
│   ├── session.py                # Shared sidebar and session-state helpers
│   └── styles.py                 # Global CSS injected on every page
└── tests/
    ├── test_cleaning.py          # 8 tests: schema, dedup, imputation, weekday
    ├── test_features.py          # 6 tests: feature set, leakage assertion
    ├── test_model.py             # 3 tests: fit, metrics, persistence
    └── test_predict.py           # 4 tests: views estimate, tertile, keys, label
```

---

## Machine Learning Pipeline

| Step | Detail |
|---|---|
| **Target** | `views` (post-publication view count) |
| **Features** | `content_type`, `posting_hour`, `day_of_week`, `caption_length`, `hashtags_count` |
| **Split** | 80 % train / 20 % test, `random_state = 42` |
| **Models** | Linear Regression; Random Forest (120 trees, max depth 12) |
| **Preprocessing** | `sklearn.Pipeline` → `OneHotEncoder` + `StandardScaler` |
| **Evaluation** | MAE, RMSE, R² on held-out 20 % |
| **Selection** | Highest R²; ties by RMSE, then MAE |
| **Persistence** | `joblib` pipelines + JSON metadata in `models/` |

### Leakage Boundary
`likes`, `comments`, `shares`, `saves`, and `engagement_rate` are **post-publication** — unavailable before publishing. The code asserts in `src/features.py` that none of them enter the model feature set. This assertion is verified by the test suite.

---

## Demo Walkthrough (for Viva / Practical)

| Step | Page | Action |
|---|---|---|
| 1 | Sidebar | Sample data loads automatically on startup |
| 2 | Dashboard | View KPIs, monthly trend, and Today's Brief banner |
| 3 | Content Analytics | Compare Reel / Image / Carousel / Video performance |
| 4 | Time Analytics | View hour-of-day heatmap and best posting windows |
| 5 | ML Model | Click **▶ Train Models** → see MAE / RMSE / R² for both models |
| 6 | Predict Performance | Fill in content type, hour, day, caption length, hashtags → get predicted views |
| 7 | Recommendations | View data-backed cards for best content type, hour, day |
| 8 | Batch Predict | Download the template CSV, fill it, re-upload → predict all rows |
| 9 | 7-Day Planner | See the optimal posting schedule for the coming week |
| 10 | Goal Tracker | Set a views target and inspect the achievement-rate gauge |

---

## Technology Stack

| Library | Version | Purpose |
|---|---|---|
| Python | 3.9+ | Language |
| pandas | 2.3.3 | Data loading, cleaning, aggregation |
| numpy | 1.26.4 | Numerical operations |
| scikit-learn | 1.6.1 | Pipelines, models, metrics |
| joblib | 1.5.3 | Model persistence |
| Streamlit | 1.50.0 | Web UI |
| Plotly | 7.1.0 | Interactive charts |
| openpyxl | 3.1.5 | Excel export |
| pytest | 8.4.2 | Automated tests |

---

## Limitations

- Bundled sample is **synthetic** (seed 42). Metrics on it describe the generator, not a real audience.
- Predictions are **correlational**, not causal.
- Single 80/20 split — metrics carry unquantified variance.
- RF tree spread ≠ a statistical confidence interval.
- One CSV at a time; views prediction only; no live platform API.

---

*Academic prototype. No guarantee of real-world post performance.*
