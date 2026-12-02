from datetime import datetime

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.export import to_csv_bytes
from src.features import get_model_features
from src.model import models_exist, train
from src.predict import predict
from src.recommend import get_now_recommendation
from src.session import setup_sidebar
from src.styles import plotly_layout

df = setup_sidebar()

st.markdown(
    "<div class='ph'>"
    "<h1 class='ph-title'>Predict Performance</h1>"
    "<p class='ph-sub'>Estimate potential views before you publish — using only pre-publication attributes</p>"
    "</div>",
    unsafe_allow_html=True,
)

if df is None or df.empty:
    st.markdown(
        "<div class='empty-state'>"
        "<div class='empty-state-icon'>📭</div>"
        "<div class='empty-state-title'>No data loaded</div>"
        "<div class='empty-state-sub'>Load a dataset from the sidebar first.</div>"
        "</div>",
        unsafe_allow_html=True,
    )
    st.stop()

# ── Auto-train if models are missing ─────────────────────────────────────────
if not models_exist():
    with st.spinner("Training ML models on your data — this takes a few seconds…"):
        try:
            X, y = get_model_features(df)
            train(X, y)
        except Exception as exc:
            st.error(f"Model training failed: {exc}")
            st.stop()
    st.success("Models trained successfully!")

# ── Auto-fill button ──────────────────────────────────────────────────────────
now_rec = get_now_recommendation(df)

col_btn, _ = st.columns([2, 5])
with col_btn:
    if st.button("⚡ Auto-fill for Right Now",
                 help="Pre-fills the form with today's best options"):
        st.session_state["_qf_content_type"]   = now_rec["best_content_type"]
        st.session_state["_qf_posting_hour"]   = now_rec["best_upcoming_hour"]
        st.session_state["_qf_day_of_week"]    = now_rec["current_day"]
        st.session_state["_qf_caption_length"] = 150
        st.session_state["_qf_hashtags_count"] = 10
        st.rerun()

# ── Input form ────────────────────────────────────────────────────────────────
content_types = sorted(df["content_type"].unique().tolist())
days_of_week  = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

default_ct  = st.session_state.get("_qf_content_type",    content_types[0] if content_types else "Reel")
default_hr  = st.session_state.get("_qf_posting_hour",    12)
default_dow = st.session_state.get("_qf_day_of_week",     datetime.now().strftime("%A"))
default_cap = st.session_state.get("_qf_caption_length",  150)
default_htg = st.session_state.get("_qf_hashtags_count",  5)

ct_index  = content_types.index(default_ct)  if default_ct  in content_types else 0
dow_index = days_of_week.index(default_dow)  if default_dow in days_of_week  else 0

st.markdown(
    "<div class='form-card'>"
    "<div class='form-card-title'>Post Attributes</div>"
    "<div class='form-card-sub'>Fill in what you know before hitting Post</div>",
    unsafe_allow_html=True,
)

with st.form("predict_form"):
    col1, col2 = st.columns(2, gap="medium")
    with col1:
        content_type = st.selectbox("Content Type",   content_types, index=ct_index)
        day_of_week  = st.selectbox("Day of Week",    days_of_week,  index=dow_index)
        posting_hour = st.slider("Posting Hour",      0, 23,         int(default_hr))
    with col2:
        caption_length = st.number_input(
            "Caption Length (chars)", min_value=0, max_value=2200, value=int(default_cap)
        )
        hashtags_count = st.number_input(
            "Number of Hashtags",     min_value=0, max_value=30,   value=int(default_htg)
        )
    submitted = st.form_submit_button(
        "Predict Performance", type="primary", use_container_width=True
    )

st.markdown("</div>", unsafe_allow_html=True)

if not submitted:
    st.stop()

# ── Run prediction ────────────────────────────────────────────────────────────
row = pd.DataFrame([{
    "content_type":   content_type,
    "posting_hour":   int(posting_hour),
    "day_of_week":    day_of_week,
    "caption_length": int(caption_length),
    "hashtags_count": int(hashtags_count),
}])

try:
    result = predict(row)
except Exception as exc:
    st.error(f"Prediction failed: {exc}")
    st.stop()

views  = result["predicted_views"]
label  = result["label"]
lo, hi = result["thresholds"]

# ── Prediction result card ────────────────────────────────────────────────────
def _fmt(n):
    if n >= 1_000_000: return f"{n/1_000_000:.1f}M"
    if n >= 1_000:     return f"{n/1_000:.1f}K"
    return f"{n:,.0f}"

label_colors = {"Low": "#EF4444", "Medium": "#F59E0B", "High": "#10B981"}
label_color  = label_colors.get(label, "#6C4CF1")
hist_avg     = float(df["views"].mean())
delta_pct    = (views - hist_avg) / hist_avg * 100 if hist_avg else 0
delta_sign   = "+" if delta_pct >= 0 else ""

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

col_res, col_ctx = st.columns([3, 2], gap="small")

with col_res:
    st.markdown(
        "<div class='pred-result'>"
        "<div class='pred-result-label'>Estimated Views</div>"
        f"<div class='pred-result-value'>{_fmt(views)}</div>"
        "<div class='pred-result-unit'>predicted view count</div>"
        f"<div class='pred-label-badge'>{label} Reach</div>"
        "</div>",
        unsafe_allow_html=True,
    )

with col_ctx:
    st.markdown(
        "<div class='chart-card' style='height:100%;box-sizing:border-box;'>"
        "<div class='chart-card-title'>Context</div>"
        "<div class='chart-card-sub'></div>",
        unsafe_allow_html=True,
    )
    for lbl, val, clr in [
        ("Dataset average",  f"{_fmt(hist_avg)} views",            "#1F2937"),
        ("vs average",       f"{delta_sign}{delta_pct:.1f}%",      "#10B981" if delta_pct >= 0 else "#EF4444"),
        ("Low threshold",    f"< {_fmt(lo)}",                      "#EF4444"),
        ("High threshold",   f"> {_fmt(hi)}",                      "#10B981"),
        ("Model used",       result.get("best_model", "—").replace("_", " ").title(), "#6C4CF1"),
    ]:
        st.markdown(
            f"<div class='model-metric'>"
            f"<span class='model-metric-label'>{lbl}</span>"
            f"<span class='model-metric-value' style='color:{clr};'>{val}</span>"
            f"</div>",
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

# ── Gauge chart ───────────────────────────────────────────────────────────────
max_gauge = max(float(df["views"].quantile(0.95)), views * 1.1)

fig_g = go.Figure(go.Indicator(
    mode="gauge+number",
    value=views,
    number={"suffix": " views", "font": {"size": 24, "family": "Inter"}},
    gauge={
        "axis": {"range": [0, max_gauge], "tickwidth": 1, "tickfont": {"size": 10}},
        "bar":  {"color": label_color, "thickness": 0.22},
        "bgcolor": "white",
        "steps": [
            {"range": [0,         lo],        "color": "#FEE2E2"},
            {"range": [lo,        hi],        "color": "#FEF3C7"},
            {"range": [hi, max_gauge],        "color": "#D1FAE5"},
        ],
        "threshold": {
            "line": {"color": "#1F2937", "width": 2},
            "thickness": 0.75, "value": views,
        },
    },
    title={"text": "Performance Gauge", "font": {"size": 14, "family": "Inter"}},
))
fig_g.update_layout(
    height=240,
    margin=dict(t=40, b=10, l=20, r=20),
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter"),
)
st.plotly_chart(fig_g, use_container_width=True)

# ── RF spread ─────────────────────────────────────────────────────────────────
if result.get("spread"):
    sp = result["spread"]
    with st.expander("Random Forest Tree Spread — Model Uncertainty"):
        st.caption("Shows disagreement among the 120 trees. Not a statistical confidence interval.")
        s1, s2, s3, s4 = st.columns(4)
        s1.metric("Min",     f"{sp['min']:,.0f}")
        s2.metric("Max",     f"{sp['max']:,.0f}")
        s3.metric("Std Dev", f"{sp['std']:,.0f}")
        s4.metric("P10–P90", f"{sp['p10']:,.0f} – {sp['p90']:,.0f}")
        fig_sp = go.Figure(go.Histogram(
            x=sp["predictions"], nbinsx=30,
            marker_color="#6C4CF1", opacity=0.75,
        ))
        fig_sp.add_vline(
            x=views, line_dash="dash", line_color="#EF4444",
            annotation_text="Mean prediction", annotation_position="top right",
        )
        fig_sp = plotly_layout(fig_sp, 220)
        fig_sp.update_layout(xaxis_title="Views", yaxis_title="Trees")
        st.plotly_chart(fig_sp, use_container_width=True)

# ── What-If table ─────────────────────────────────────────────────────────────
st.markdown(
    "<div class='chart-card'>"
    "<div class='chart-card-title'>Sensitivity Analysis — What If?</div>"
    "<div class='chart-card-sub'>Effect on predicted views when you change one attribute, keeping the rest fixed</div>",
    unsafe_allow_html=True,
)

what_if_rows = []
for ct_var in sorted(df["content_type"].unique()):
    r_var = pd.DataFrame([{
        "content_type": ct_var, "posting_hour": int(posting_hour),
        "day_of_week": day_of_week, "caption_length": int(caption_length),
        "hashtags_count": int(hashtags_count),
    }])
    try:
        r     = predict(r_var)
        delta = r["predicted_views"] - views
        what_if_rows.append({
            "Change":           f"Content Type → {ct_var}",
            "Predicted Views":  f"{r['predicted_views']:,.0f}",
            "Delta":            f"{'+'if delta>=0 else ''}{delta:,.0f}",
            "Label":            r["label"],
        })
    except Exception:
        pass

for dow_var in days_of_week:
    if dow_var == day_of_week:
        continue
    r_var = pd.DataFrame([{
        "content_type": content_type, "posting_hour": int(posting_hour),
        "day_of_week": dow_var, "caption_length": int(caption_length),
        "hashtags_count": int(hashtags_count),
    }])
    try:
        r     = predict(r_var)
        delta = r["predicted_views"] - views
        what_if_rows.append({
            "Change":           f"Day → {dow_var}",
            "Predicted Views":  f"{r['predicted_views']:,.0f}",
            "Delta":            f"{'+'if delta>=0 else ''}{delta:,.0f}",
            "Label":            r["label"],
        })
    except Exception:
        pass

if what_if_rows:
    st.dataframe(pd.DataFrame(what_if_rows), use_container_width=True, hide_index=True)

st.markdown("</div>", unsafe_allow_html=True)

# ── Prediction history ────────────────────────────────────────────────────────
if "pred_history" not in st.session_state:
    st.session_state["pred_history"] = []
st.session_state["pred_history"].append({
    "Time":            datetime.now().strftime("%H:%M:%S"),
    "Content Type":    content_type,
    "Hour":            posting_hour,
    "Day":             day_of_week,
    "Caption Len":     caption_length,
    "Hashtags":        hashtags_count,
    "Predicted Views": round(views),
    "Label":           label,
})

st.markdown(
    "<div class='chart-card'>"
    "<div class='chart-card-title'>Prediction History — This Session</div>"
    "<div class='chart-card-sub'></div>",
    unsafe_allow_html=True,
)
history = st.session_state["pred_history"]
if history:
    hist_df = pd.DataFrame(history)
    st.dataframe(hist_df, use_container_width=True, hide_index=True)
    col_dl, col_cl, _ = st.columns([2, 1, 3])
    with col_dl:
        st.download_button(
            "Download CSV", data=to_csv_bytes(hist_df),
            file_name="prediction_history.csv", mime="text/csv",
        )
    with col_cl:
        if st.button("Clear"):
            st.session_state["pred_history"] = []
            st.rerun()
st.markdown("</div>", unsafe_allow_html=True)

st.markdown(
    "<div class='strip info' style='margin-top:16px;'>"
    "Predictions are based on historical patterns in your dataset. Real-world performance "
    "also depends on content quality, trending topics, and platform algorithm changes."
    "</div>",
    unsafe_allow_html=True,
)
