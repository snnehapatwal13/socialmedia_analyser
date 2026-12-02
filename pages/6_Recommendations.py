from datetime import datetime

import pandas as pd
import plotly.express as px
import streamlit as st

from src.model import models_exist
from src.recommend import get_best_combo, get_now_recommendation, get_recommendations
from src.session import setup_sidebar
from src.styles import CT_COLORS, plotly_layout

df = setup_sidebar()

st.markdown(
    "<div class='ph'>"
    "<h1 class='ph-title'>Recommendations</h1>"
    "<p class='ph-sub'>Data-driven suggestions derived from your post history — not generic benchmarks</p>"
    "</div>",
    unsafe_allow_html=True,
)

if df is None or df.empty:
    st.markdown("<div class='empty-state'><div class='empty-state-icon'>📭</div>"
                "<div class='empty-state-title'>No data loaded</div>"
                "<div class='empty-state-sub'>Load a dataset from the sidebar first.</div></div>",
                unsafe_allow_html=True)
    st.stop()

recs    = get_recommendations(df)
now_rec = get_now_recommendation(df)
combo   = get_best_combo(df)


def _fmt(n):
    if n >= 1_000_000: return f"{n/1_000_000:.1f}M"
    if n >= 1_000:     return f"{n/1_000:.1f}K"
    return f"{n:,.0f}"


# ── Now banner ─────────────────────────────────────────────────────────────────
now_views_est = ""
if models_exist():
    try:
        from src.predict import predict
        now_row = pd.DataFrame([{
            "content_type":   now_rec["best_content_type"],
            "posting_hour":   now_rec["best_upcoming_hour"],
            "day_of_week":    now_rec["current_day"],
            "caption_length": 150,
            "hashtags_count": 10,
        }])
        now_result    = predict(now_row)
        now_views_est = f" · Est. {_fmt(now_result['predicted_views'])} views ({now_result['label']})"
    except Exception:
        pass

st.markdown(
    "<div class='now-banner'><div class='now-dot'></div>"
    f"<div>It's <b>{now_rec['current_day']}</b>, {now_rec['current_hour']:02d}:00 — "
    f"Best to post a <b>{now_rec['best_content_type']}</b> at "
    f"<b>{now_rec['best_upcoming_hour']:02d}:00</b>{now_views_est}</div>"
    "</div>",
    unsafe_allow_html=True,
)

# ── 4 Recommendation cards ────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4, gap="small")

ct_col = CT_COLORS.get(recs["best_content_type"], "#6C4CF1")
with c1:
    st.markdown(
        "<div class='rec-card'>"
        "<div class='rec-card-label'>Best Content Type</div>"
        f"<div class='rec-card-value'>{recs['best_content_type']}</div>"
        f"<div class='rec-card-sub'>avg {_fmt(recs['best_content_mean_views'])} views</div>"
        "</div>",
        unsafe_allow_html=True,
    )
with c2:
    st.markdown(
        "<div class='rec-card'>"
        "<div class='rec-card-label'>Best Posting Hour</div>"
        f"<div class='rec-card-value'>{recs['best_hour']:02d}:00</div>"
        f"<div class='rec-card-sub'>avg {_fmt(recs['best_hour_mean_views'])} views</div>"
        "</div>",
        unsafe_allow_html=True,
    )
with c3:
    st.markdown(
        "<div class='rec-card'>"
        "<div class='rec-card-label'>Best 3-Hour Window</div>"
        f"<div class='rec-card-value' style='font-size:1.05rem;'>{recs['best_hour_window']}</div>"
        f"<div class='rec-card-sub'>peak posting window</div>"
        "</div>",
        unsafe_allow_html=True,
    )
with c4:
    st.markdown(
        "<div class='rec-card'>"
        "<div class='rec-card-label'>Best Day of Week</div>"
        f"<div class='rec-card-value'>{recs['best_day']}</div>"
        f"<div class='rec-card-sub'>avg {_fmt(recs['best_day_mean_views'])} views</div>"
        "</div>",
        unsafe_allow_html=True,
    )

st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

# ── Best combination ───────────────────────────────────────────────────────────
st.markdown(
    "<div class='combo-card'>"
    "<div class='combo-card-title'>Best Overall Combination</div>"
    f"<div class='combo-card-value'>{combo['content_type']} · {combo['day_of_week']} · {combo['posting_hour']:02d}:00</div>"
    f"<div class='combo-card-sub'>avg {_fmt(combo['mean_views'])} views per post using this combination</div>"
    "</div>",
    unsafe_allow_html=True,
)

# ── Detailed breakdown tabs ────────────────────────────────────────────────────
tab_ct, tab_hr, tab_dow = st.tabs(["Content Type", "Posting Hour", "Day of Week"])

with tab_ct:
    col_l, col_r = st.columns(2, gap="small")
    with col_l:
        fig = px.bar(
            recs["content_perf"].sort_values("mean_views", ascending=False),
            x="content_type", y="mean_views", color="content_type",
            color_discrete_map=CT_COLORS,
            labels={"mean_views": "Mean Views", "content_type": ""},
            text="mean_views",
        )
        fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside", marker_line_width=0)
        fig = plotly_layout(fig, 280)
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    with col_r:
        st.dataframe(
            recs["content_perf"].rename(columns={
                "content_type": "Type", "mean_views": "Mean Views",
                "median_views": "Median Views", "count": "Posts",
            }).style.format({"Mean Views": "{:,.0f}", "Median Views": "{:,.0f}"}),
            use_container_width=True, hide_index=True,
        )

with tab_hr:
    fig2 = px.line(
        recs["hour_perf"].sort_values("posting_hour"),
        x="posting_hour", y="mean_views", markers=True,
        labels={"mean_views": "Mean Views", "posting_hour": "Hour (0–23)"},
        color_discrete_sequence=["#6C4CF1"],
    )
    fig2.add_vline(x=recs["best_hour"], line_dash="dash", line_color="#EF4444",
                   annotation_text=f"Best: {recs['best_hour']:02d}:00", annotation_position="top right")
    fig2 = plotly_layout(fig2, 300)
    st.plotly_chart(fig2, use_container_width=True)

with tab_dow:
    col_l3, col_r3 = st.columns(2, gap="small")
    with col_l3:
        fig3 = px.bar(
            recs["dow_perf"].sort_values("mean_views", ascending=False),
            x="day_of_week", y="mean_views",
            color="mean_views", color_continuous_scale=["#EDE9FE", "#6C4CF1"],
            labels={"mean_views": "Mean Views", "day_of_week": ""},
        )
        fig3.update_traces(marker_line_width=0)
        fig3 = plotly_layout(fig3, 280)
        fig3.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig3, use_container_width=True)
    with col_r3:
        st.dataframe(
            recs["dow_perf"].rename(columns={
                "day_of_week": "Day", "mean_views": "Mean Views", "count": "Posts",
            }).style.format({"Mean Views": "{:,.0f}"}),
            use_container_width=True, hide_index=True,
        )

# ── Next Steps ─────────────────────────────────────────────────────────────────
st.markdown("<div class='section-title'>Action Plan</div>", unsafe_allow_html=True)
st.markdown(
    "<div class='chart-card'>"
    f"<div style='margin-bottom:12px;font-size:0.9rem;color:#1F2937;'>"
    f"<b>1.</b> Post your next <b>{recs['best_content_type']}</b> during "
    f"<b>{recs['best_hour_window']}</b> on a <b>{recs['best_day']}</b> for the highest expected views.</div>"
    f"<div style='margin-bottom:12px;font-size:0.9rem;color:#1F2937;'>"
    f"<b>2.</b> Right now, schedule a <b>{now_rec['best_content_type']}</b> post "
    f"for <b>{now_rec['best_upcoming_hour']:02d}:00</b> today.</div>"
    f"<div style='font-size:0.9rem;color:#1F2937;'>"
    f"<b>3.</b> Verify the estimate on the <b>Predict Performance</b> page by filling in "
    f"your planned caption length and hashtag count.</div>"
    "</div>",
    unsafe_allow_html=True,
)

st.markdown(
    "<div class='strip info'>Recommendations are correlational, not causal. Only options present "
    "in the dataset can be recommended; small groups can dominate averages.</div>",
    unsafe_allow_html=True,
)
