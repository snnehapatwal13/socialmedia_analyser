from typing import List

import pandas as pd
import plotly.express as px
import streamlit as st

from src.export import to_csv_bytes
from src.model import models_exist
from src.predict import predict
from src.session import setup_sidebar

df_clean = setup_sidebar()

st.markdown("<div class='ph'><h1 class='ph-title'>Batch Predict</h1>"
            "<p class='ph-sub'>Predict views for multiple planned posts at once by uploading a CSV</p></div>",
            unsafe_allow_html=True)

if not models_exist():
    st.warning("No trained model found. Go to **ML Model** and click **Train Models** first.")
    st.stop()

# ── Template download ─────────────────────────────────────────────────────────
st.subheader("1. Download Template")
st.markdown("Your CSV needs these columns: `content_type`, `posting_hour`, `day_of_week`, `caption_length`, `hashtags_count`")

template = (
    "content_type,posting_hour,day_of_week,caption_length,hashtags_count\n"
    "Reel,9,Monday,150,8\n"
    "Image,12,Wednesday,300,5\n"
    "Carousel,18,Friday,200,10\n"
)
st.download_button(
    "⬇ Download Template CSV",
    data=template.encode("utf-8"),
    file_name="batch_predict_template.csv",
    mime="text/csv",
)

st.divider()

# ── Confidence helper ─────────────────────────────────────────────────────────
def _confidence_note(ct: str, hour: int) -> str:
    if df_clean is None:
        return "—"
    block = (hour // 3) * 3
    similar = df_clean[
        (df_clean["content_type"] == ct) &
        (df_clean["posting_hour"] >= block) &
        (df_clean["posting_hour"] < block + 3)
    ]
    n = len(similar)
    return f"Based on {n} similar posts" if n > 0 else "No similar posts in history"

# ── Label color helper ────────────────────────────────────────────────────────
def _color_label(val: str) -> str:
    return {
        "Low":    "background-color: #ffb3ba",
        "Medium": "background-color: #ffe082",
        "High":   "background-color: #b9f6ca",
    }.get(str(val), "")

def _run_batch(rows_df: pd.DataFrame) -> pd.DataFrame:
    REQUIRED = ["content_type", "posting_hour", "day_of_week", "caption_length", "hashtags_count"]
    missing = [c for c in REQUIRED if c not in rows_df.columns]
    if missing:
        st.error(f"Missing columns: {missing}")
        return pd.DataFrame()
    results: List[dict] = []
    for _, row in rows_df.iterrows():
        feat = pd.DataFrame([{
            "content_type":   str(row["content_type"]),
            "posting_hour":   int(row["posting_hour"]),
            "day_of_week":    str(row["day_of_week"]),
            "caption_length": int(row["caption_length"]),
            "hashtags_count": int(row["hashtags_count"]),
        }])
        try:
            res = predict(feat)
            results.append({
                "content_type":   feat.iloc[0]["content_type"],
                "posting_hour":   feat.iloc[0]["posting_hour"],
                "day_of_week":    feat.iloc[0]["day_of_week"],
                "caption_length": feat.iloc[0]["caption_length"],
                "hashtags_count": feat.iloc[0]["hashtags_count"],
                "predicted_views": int(res["predicted_views"]),
                "label":           res["label"],
                "confidence_note": _confidence_note(
                    feat.iloc[0]["content_type"], int(feat.iloc[0]["posting_hour"])
                ),
            })
        except Exception as e:
            results.append({
                "content_type": str(row.get("content_type", "?")),
                "posting_hour": str(row.get("posting_hour", "?")),
                "day_of_week":  str(row.get("day_of_week", "?")),
                "caption_length": str(row.get("caption_length", "?")),
                "hashtags_count": str(row.get("hashtags_count", "?")),
                "predicted_views": "ERROR",
                "label": "—",
                "confidence_note": str(e),
            })
    return pd.DataFrame(results)

def _show_results(results_df: pd.DataFrame) -> None:
    st.dataframe(
        results_df.style.map(_color_label, subset=["label"])
        .format({"predicted_views": lambda v: f"{v:,}" if isinstance(v, int) else v}),
        use_container_width=True, hide_index=True,
    )
    st.download_button(
        "⬇ Download Results CSV",
        data=to_csv_bytes(results_df),
        file_name="batch_predictions.csv",
        mime="text/csv",
    )
    label_counts = results_df["label"].value_counts().reset_index()
    label_counts.columns = ["label", "count"]
    if not label_counts.empty:
        fig = px.pie(
            label_counts, values="count", names="label",
            color="label",
            color_discrete_map={"Low": "#ef476f", "Medium": "#ffd166", "High": "#06d6a0"},
            hole=0.45,
            title="Prediction Breakdown",
        )
        fig.update_layout(height=280)
        st.plotly_chart(fig, use_container_width=True)

# ── Upload section ────────────────────────────────────────────────────────────
st.subheader("2. Upload Planned Posts CSV")
uploaded = st.file_uploader("Choose CSV", type=["csv"], key="batch_upload")

if uploaded is not None:
    try:
        raw = pd.read_csv(uploaded)
        st.success(f"✓ {len(raw)} rows loaded")
        st.dataframe(raw.head(), use_container_width=True)
        results = _run_batch(raw)
        if not results.empty:
            st.divider()
            st.subheader("Prediction Results")
            _show_results(results)
    except Exception as e:
        st.error(f"Failed to read file: {e}")

st.divider()

# ── Manual entry ──────────────────────────────────────────────────────────────
st.subheader("3. Or Add Posts Manually")

if "manual_batch" not in st.session_state:
    st.session_state["manual_batch"] = []

content_types_avail = (
    sorted(df_clean["content_type"].unique().tolist()) if df_clean is not None
    else ["Reel", "Image", "Carousel", "Video"]
)
days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

with st.form("manual_add_form", clear_on_submit=True):
    mc1, mc2, mc3 = st.columns(3)
    m_ct  = mc1.selectbox("Content Type",   content_types_avail)
    m_hr  = mc2.slider("Posting Hour",       0, 23, 9)
    m_dow = mc3.selectbox("Day of Week",     days)
    mc4, mc5 = st.columns(2)
    m_cap  = mc4.number_input("Caption Length", 0, 2200, 150)
    m_hash = mc5.number_input("Hashtags",        0,   30,   5)
    add_clicked = st.form_submit_button("➕ Add to Batch")

if add_clicked:
    st.session_state["manual_batch"].append({
        "content_type":   m_ct,
        "posting_hour":   int(m_hr),
        "day_of_week":    m_dow,
        "caption_length": int(m_cap),
        "hashtags_count": int(m_hash),
    })

if st.session_state["manual_batch"]:
    batch_df = pd.DataFrame(st.session_state["manual_batch"])
    st.dataframe(batch_df, use_container_width=True, hide_index=True)
    col_run, col_clear = st.columns([1, 1])
    with col_run:
        if st.button("▶ Run Batch Prediction", type="primary", use_container_width=True):
            results2 = _run_batch(batch_df)
            if not results2.empty:
                st.subheader("Batch Results")
                _show_results(results2)
    with col_clear:
        if st.button("🗑 Clear Batch", use_container_width=True):
            st.session_state["manual_batch"] = []
            st.rerun()
