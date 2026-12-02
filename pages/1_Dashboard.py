from datetime import timedelta

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.analytics import compute_kpis, content_type_stats, hour_stats, monthly_trend, top_posts, weekday_stats
from src.recommend import get_now_recommendation
from src.session import setup_sidebar
from src.styles import CT_COLORS, CHART_COLORS, kpi_card, plotly_layout

df = setup_sidebar()

# ── Page header ────────────────────────────────────────────────────────────────
profile = st.session_state.get("_profile_info")
if profile:
    st.markdown(
        "<div class='ph'>"
        f"<h1 class='ph-title'>Welcome, @{profile['username']}</h1>"
        f"<p class='ph-sub'>{profile['name']} · {profile['stats']['followers']:,} followers · "
        "Performance overview</p>"
        "</div>",
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        "<div class='ph'>"
        "<h1 class='ph-title'>Dashboard</h1>"
        "<p class='ph-sub'>Overview of your social media performance — 2,000 post sample dataset</p>"
        "</div>",
        unsafe_allow_html=True,
    )

if df is None or df.empty:
    st.markdown(
        "<div class='empty-state'><div class='empty-state-icon'>📭</div>"
        "<div class='empty-state-title'>No data loaded</div>"
        "<div class='empty-state-sub'>Paste a social media URL in the sidebar.</div></div>",
        unsafe_allow_html=True,
    )
    st.stop()

# ── Compute ────────────────────────────────────────────────────────────────────
kpis    = compute_kpis(df)
ct_data = content_type_stats(df)
hr_data = hour_stats(df)
mo_data = monthly_trend(df)
tp_data = top_posts(df, n=10)
now_rec = get_now_recommendation(df)


def _fmt(n: float) -> str:
    if n >= 1_000_000: return f"{n/1_000_000:.1f}M"
    if n >= 1_000:     return f"{n/1_000:.1f}K"
    return f"{n:,.0f}"


# ── Now banner ─────────────────────────────────────────────────────────────────
st.markdown(
    "<div class='now-banner'><div class='now-dot'></div>"
    f"<div><b>Right now</b> — Best to post a <b>{now_rec['best_content_type']}</b> "
    f"at <b>{now_rec['best_upcoming_hour']:02d}:00</b> today ({now_rec['current_day']}). "
    f"Avg <b>{_fmt(now_rec['best_content_mean_views'])}</b> views for this type on this day.</div></div>",
    unsafe_allow_html=True,
)

# ── KPI row ────────────────────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4, gap="small")
avg_eng = kpis.get("avg_engagement_rate", 0)
with c1:
    st.markdown(kpi_card(_fmt(kpis["total_posts"]), "Total Posts",       "✦", "purple"), unsafe_allow_html=True)
with c2:
    st.markdown(kpi_card(_fmt(kpis["total_views"]), "Total Views",       "▲", "green"),  unsafe_allow_html=True)
with c3:
    st.markdown(kpi_card(_fmt(kpis["avg_views"]),   "Avg Views / Post",  "◎", "amber"),  unsafe_allow_html=True)
with c4:
    st.markdown(kpi_card(f"{avg_eng:.1%}",           "Avg Engagement",   "♥", "blue"),   unsafe_allow_html=True)

st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

# ── Row 1: Content type bar + Monthly trend ────────────────────────────────────
col_l, col_r = st.columns(2, gap="small")

with col_l:
    st.markdown("<div class='chart-card'><div class='chart-card-title'>Avg Views by Content Type</div><div class='chart-card-sub'>Which format gets the most reach</div>", unsafe_allow_html=True)
    fig1 = px.bar(ct_data, x="content_type", y="mean_views", color="content_type",
                  color_discrete_map=CT_COLORS, labels={"mean_views": "Avg Views", "content_type": ""},
                  text="mean_views")
    fig1.update_traces(texttemplate="%{text:,.0f}", textposition="outside", marker_line_width=0, textfont_size=11)
    fig1 = plotly_layout(fig1, 280)
    fig1.update_layout(showlegend=False)
    st.plotly_chart(fig1, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with col_r:
    st.markdown("<div class='chart-card'><div class='chart-card-title'>Monthly Views Trend</div><div class='chart-card-sub'>Total views per calendar month</div>", unsafe_allow_html=True)
    fig2 = px.area(mo_data, x="month", y="total_views",
                   labels={"total_views": "Total Views", "month": ""},
                   color_discrete_sequence=["#6C4CF1"])
    fig2.update_traces(fill="tozeroy", fillcolor="rgba(108,76,241,0.1)", line=dict(color="#6C4CF1", width=2))
    fig2 = plotly_layout(fig2, 280)
    fig2.update_xaxes(tickangle=-30, tickfont_size=10)
    st.plotly_chart(fig2, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ── Row 2: Hourly bar + Donut ──────────────────────────────────────────────────
col_l2, col_r2 = st.columns(2, gap="small")

with col_l2:
    st.markdown("<div class='chart-card'><div class='chart-card-title'>Avg Views by Posting Hour</div><div class='chart-card-sub'>Optimal time window for maximum reach</div>", unsafe_allow_html=True)
    best_hr     = int(hr_data.loc[hr_data["mean_views"].idxmax(), "posting_hour"])
    bar_colors  = ["#6C4CF1" if int(h) == best_hr else "rgba(108,76,241,0.25)" for h in hr_data["posting_hour"]]
    fig3 = go.Figure(go.Bar(x=hr_data["posting_hour"], y=hr_data["mean_views"], marker_color=bar_colors,
                            hovertemplate="Hour %{x}:00<br>Avg views: %{y:,.0f}<extra></extra>"))
    fig3.add_annotation(x=best_hr, y=hr_data["mean_views"].max(), text=f"Peak {best_hr:02d}:00",
                        showarrow=True, arrowhead=2, arrowcolor="#6C4CF1",
                        font=dict(color="#6C4CF1", size=11, family="Inter"),
                        bgcolor="white", bordercolor="#6C4CF1", borderwidth=1, yshift=20)
    fig3 = plotly_layout(fig3, 280)
    st.plotly_chart(fig3, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with col_r2:
    st.markdown("<div class='chart-card'><div class='chart-card-title'>Content Type Distribution</div><div class='chart-card-sub'>Share of posts by format</div>", unsafe_allow_html=True)
    ct_counts          = df["content_type"].value_counts().reset_index()
    ct_counts.columns = ["content_type", "count"]
    fig4 = px.pie(ct_counts, names="content_type", values="count",
                  color="content_type", color_discrete_map=CT_COLORS, hole=0.52)
    fig4.update_traces(textposition="outside", textinfo="label+percent", textfont_size=11,
                       pull=[0.03] * len(ct_counts))
    fig4 = plotly_layout(fig4, 280)
    fig4.update_layout(showlegend=False, margin=dict(t=20, b=20, l=40, r=40))
    st.plotly_chart(fig4, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ── Row 3: Performance breakdown + Top posts ──────────────────────────────────
col_perf, col_top = st.columns([1, 2], gap="small")

with col_perf:
    st.markdown("<div class='chart-card'><div class='chart-card-title'>Performance Breakdown</div><div class='chart-card-sub'>Reach distribution</div>", unsafe_allow_html=True)
    lo_t  = float(df["views"].quantile(0.333))
    hi_t  = float(df["views"].quantile(0.667))
    n_hi  = int((df["views"] > hi_t).sum())
    n_med = int(((df["views"] >= lo_t) & (df["views"] <= hi_t)).sum())
    n_low = int((df["views"] < lo_t).sum())
    total = len(df)
    for label, count, color in [("High Reach", n_hi, "#10B981"), ("Medium Reach", n_med, "#F59E0B"), ("Low Reach", n_low, "#EF4444")]:
        pct = count / total * 100 if total else 0
        st.markdown(
            f"<div class='prog-row'><div class='prog-label'>"
            f"<span style='display:flex;align-items:center;gap:6px;'>"
            f"<span style='width:8px;height:8px;border-radius:50%;background:{color};display:inline-block;'></span>"
            f"{label}</span><span style='color:#6B7280;font-size:0.78rem;'>{count:,} · {pct:.0f}%</span></div>"
            f"<div class='prog-track'><div class='prog-fill' style='width:{pct:.1f}%;background:{color};'></div></div></div>",
            unsafe_allow_html=True,
        )
    best_ct  = ct_data.iloc[0]["content_type"]
    wd_data  = weekday_stats(df)
    best_dow = wd_data.loc[wd_data["mean_views"].idxmax(), "day_of_week"]
    st.markdown(
        f"<div style='margin-top:16px;padding:12px;background:#F8F9FC;border-radius:10px;font-size:0.82rem;'>"
        f"<div style='margin-bottom:6px;'><span style='color:#6B7280;'>Best type</span>&nbsp;"
        f"<b style='color:#1F2937;'>{best_ct}</b></div>"
        f"<div><span style='color:#6B7280;'>Best day</span>&nbsp;<b style='color:#1F2937;'>{best_dow}</b></div></div>",
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

with col_top:
    st.markdown("<div class='chart-card'><div class='chart-card-title'>Top 10 Performing Posts</div><div class='chart-card-sub'>Ranked by view count</div>", unsafe_allow_html=True)
    rank_classes = ["gold", "silver", "bronze"]
    for i, row in tp_data.iterrows():
        rank   = i + 1
        rc     = rank_classes[i] if i < 3 else ""
        ct     = row.get("content_type", "—")
        vw     = row.get("views", 0)
        dow    = row.get("day_of_week", "—")
        hr     = row.get("posting_hour", "—")
        ct_col = CT_COLORS.get(ct, "#6B7280")
        st.markdown(
            f"<div class='top-post-row'><div class='top-post-rank {rc}'>{rank}</div>"
            f"<div style='flex:1;min-width:0;'>"
            f"<span style='font-weight:600;color:#1F2937;font-size:0.85rem;'>{_fmt(vw)} views</span>"
            f"<span style='margin-left:8px;font-size:0.78rem;color:#6B7280;'>{dow} · {hr}:00</span></div>"
            f"<span class='badge' style='background:{ct_col}22;color:{ct_col};'>{ct}</span></div>",
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)
