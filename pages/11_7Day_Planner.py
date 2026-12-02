from datetime import date, timedelta
from typing import List

import pandas as pd
import streamlit as st

from src.export import to_csv_bytes
from src.model import models_exist
from src.predict import predict
from src.session import setup_sidebar

df = setup_sidebar()

st.markdown("<div class='ph'><h1 class='ph-title'>7-Day Content Planner</h1>"
            "<p class='ph-sub'>Plan your next 7 days of posts with data-backed timing and format recommendations</p></div>",
            unsafe_allow_html=True)

if df is None or df.empty:
    st.warning("No data available.")
    st.stop()

# ── Build 7-day plan ──────────────────────────────────────────────────────────
today = date.today()
overall_best_ct   = str(df.groupby("content_type")["views"].mean().idxmax())
overall_best_hour = int(df.groupby("posting_hour")["views"].mean().idxmax())

plan_rows: List[dict] = []
for i in range(7):
    d      = today + timedelta(days=i)
    day_nm = d.strftime("%A")
    day_df = df[df["day_of_week"] == day_nm]

    if len(day_df) >= 5:
        best_ct   = str(day_df.groupby("content_type")["views"].mean().idxmax())
        best_hour = int(day_df.groupby("posting_hour")["views"].mean().idxmax())
        exp_views = float(
            day_df[day_df["content_type"] == best_ct]["views"].mean()
            if len(day_df[day_df["content_type"] == best_ct]) > 0
            else day_df["views"].mean()
        )
    else:
        best_ct   = overall_best_ct
        best_hour = overall_best_hour
        exp_views = float(df[df["content_type"] == best_ct]["views"].mean())

    plan_rows.append({
        "Date":              d.strftime("%b %d"),
        "Day":               day_nm,
        "best_content_type": best_ct,
        "best_hour":         best_hour,
        "expected_views":    exp_views,
        "_date_obj":         d,
        "_day_nm":           day_nm,
    })

plan_df = pd.DataFrame(plan_rows)

# ── Card grid ─────────────────────────────────────────────────────────────────
st.subheader("Your Optimal Posting Schedule")
cols = st.columns(7)
for i, (col, row) in enumerate(zip(cols, plan_df.itertuples())):
    is_today = i == 0
    bg = "#4361ee" if is_today else "#f0f4ff"
    fc = "white"   if is_today else "#333"
    col.markdown(
        f"<div style='background:{bg};color:{fc};border-radius:10px;padding:8px;"
        f"text-align:center;font-size:0.76rem;line-height:1.5'>"
        f"<b>{row.Day[:3]}</b><br>{row.Date}<br>"
        f"<b>{row.best_content_type}</b><br>{row.best_hour:02d}:00<br>"
        f"~{row.expected_views:,.0f}v</div>",
        unsafe_allow_html=True,
    )

st.divider()

# ── Full plan table ───────────────────────────────────────────────────────────
display_df = plan_df[["Date", "Day", "best_content_type", "best_hour", "expected_views"]].copy()
display_df.columns = ["Date", "Day", "Best Content Type", "Best Hour", "Expected Views"]
st.dataframe(
    display_df.style.format({"Expected Views": "{:,.0f}", "Best Hour": "{:02d}:00"}),
    use_container_width=True, hide_index=True,
)

st.divider()

# ── Customise ─────────────────────────────────────────────────────────────────
st.subheader("Customise Your Plan")
avail_types = sorted(df["content_type"].unique().tolist())

cust1, cust2 = st.columns(2)
posts_per_week = cust1.slider("Posts per week", 1, 7, 5)
preferred_types = cust2.multiselect("Preferred content types", avail_types, default=avail_types)

filtered_plan = plan_df.copy()
if preferred_types:
    filtered_plan = filtered_plan[filtered_plan["best_content_type"].isin(preferred_types)]

if filtered_plan.empty:
    st.info("No days match the selected content types. Showing full plan.")
    filtered_plan = plan_df.copy()

filtered_plan = filtered_plan.sort_values("expected_views", ascending=False).head(posts_per_week)
filtered_plan = filtered_plan.sort_values("_date_obj")

custom_display = filtered_plan[["Date", "Day", "best_content_type", "best_hour", "expected_views"]].copy()
custom_display.columns = ["Date", "Day", "Best Content Type", "Best Hour", "Expected Views"]
st.dataframe(
    custom_display.style.format({"Expected Views": "{:,.0f}", "Best Hour": "{:02d}:00"}),
    use_container_width=True, hide_index=True,
)

st.divider()

# ── Quick prediction ──────────────────────────────────────────────────────────
st.subheader("Quick Prediction")
if not models_exist():
    st.info("Train a model on the **ML Model** page to enable quick predictions here.")
else:
    day_options = [f"{r['Day']} ({r['Date']})" for _, r in plan_df.iterrows()]
    selected_day_label = st.selectbox("Pick a day to predict", day_options)
    sel_idx = day_options.index(selected_day_label)
    sel_row = plan_df.iloc[sel_idx]

    if st.button("🔮 Predict for this day", type="primary"):
        feat = pd.DataFrame([{
            "content_type":   sel_row["best_content_type"],
            "posting_hour":   int(sel_row["best_hour"]),
            "day_of_week":    sel_row["_day_nm"],
            "caption_length": 150,
            "hashtags_count": 8,
        }])
        try:
            res = predict(feat)
            LABEL_COLORS = {"Low": "#ef476f", "Medium": "#ffd166", "High": "#06d6a0"}
            color = LABEL_COLORS.get(res["label"], "#adb5bd")
            p1, p2 = st.columns(2)
            p1.metric(
                f"Predicted Views — {sel_row['best_content_type']} at {sel_row['best_hour']:02d}:00",
                f"{res['predicted_views']:,.0f}",
            )
            p2.markdown(
                f"<div style='background:{color};border-radius:10px;padding:14px;"
                f"text-align:center;color:#fff;font-size:1.4rem;font-weight:700'>"
                f"{res['label']}</div>",
                unsafe_allow_html=True,
            )
            st.caption("Caption length 150, hashtags 8 used as defaults for this quick prediction.")
        except Exception as e:
            st.error(f"Prediction failed: {e}")

st.divider()

# ── Export ────────────────────────────────────────────────────────────────────
export_df = plan_df[["Date", "Day", "best_content_type", "best_hour", "expected_views"]].copy()
export_df.columns = ["Date", "Day", "Best Content Type", "Best Hour", "Expected Views"]
st.download_button(
    "⬇ Download 7-Day Plan CSV",
    data=to_csv_bytes(export_df),
    file_name="7day_plan.csv",
    mime="text/csv",
)
