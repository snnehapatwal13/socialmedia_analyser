import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st

from src.recommend import get_recommendations
from src.session import setup_sidebar

df_full = setup_sidebar()

st.markdown("<div class='ph'><h1 class='ph-title'>Goal Tracker</h1>"
            "<p class='ph-sub'>Set a views target and track how well your posts are hitting it</p></div>",
            unsafe_allow_html=True)

if df_full is None or df_full.empty:
    st.warning("No data available.")
    st.stop()

# ── Goal controls ─────────────────────────────────────────────────────────────
avail_types = ["All Posts"] + sorted(df_full["content_type"].unique().tolist())

ctrl1, ctrl2 = st.columns(2)
target = ctrl1.number_input(
    "Views target per post",
    min_value=100,
    value=int(df_full["views"].median() * 1.5),
    step=100,
)
track_by = ctrl2.selectbox("Track by", avail_types)

df = df_full.copy()
if track_by != "All Posts":
    df = df[df["content_type"] == track_by]

if df.empty:
    st.warning(f"No posts found for content type: {track_by}")
    st.stop()

# ── Compute stats ─────────────────────────────────────────────────────────────
hits          = df[df["views"] >= target]
misses        = df[df["views"] < target]
achieve_rate  = len(hits) / len(df) * 100 if len(df) > 0 else 0.0
avg_hit_views = float(hits["views"].mean()) if not hits.empty else 0.0
avg_gap       = float(misses.apply(lambda r: max(0, target - r["views"]), axis=1).mean()) if not misses.empty else 0.0
stretch_goal  = float(df["views"].quantile(0.75))

# ── KPI row ───────────────────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)
c1.metric("Posts Hitting Goal",      f"{len(hits):,} / {len(df):,}")
c2.metric("Achievement Rate",        f"{achieve_rate:.1f}%")
c3.metric("Avg Views (Goal Posts)",  f"{avg_hit_views:,.0f}")
c4.metric("Avg Gap (Missed Posts)",  f"{avg_gap:,.0f}")

st.divider()

# ── Gauge chart ───────────────────────────────────────────────────────────────
col_g, col_s = st.columns([1, 1])

with col_g:
    st.subheader("Goal Achievement Rate")
    fig_gauge = go.Figure(go.Indicator(
        mode="gauge+number",
        value=achieve_rate,
        number={"suffix": "%", "font": {"size": 36}},
        gauge={
            "axis": {"range": [0, 100]},
            "bar":  {"color": "#4361ee"},
            "steps": [
                {"range": [0,  33], "color": "#ffd6d6"},
                {"range": [33, 67], "color": "#fff3cd"},
                {"range": [67, 100], "color": "#d4edda"},
            ],
            "threshold": {
                "line": {"color": "#4361ee", "width": 4},
                "thickness": 0.85,
                "value": achieve_rate,
            },
        },
    ))
    fig_gauge.update_layout(height=260, margin=dict(t=30, b=10))
    st.plotly_chart(fig_gauge, use_container_width=True)

with col_s:
    st.subheader("Stretch Goal")
    st.markdown(
        f"<div style='background:#f0f4ff;border-radius:10px;padding:20px;margin-top:10px'>"
        f"<div style='font-size:0.9rem;color:#6c757d'>75th percentile of views</div>"
        f"<div style='font-size:2rem;font-weight:700;color:#4361ee'>{stretch_goal:,.0f} views</div>"
        f"<div style='font-size:0.85rem;color:#6c757d'>If you hit the top 25%, you'd get "
        f"<b>{stretch_goal:,.0f}</b> views per post</div></div>",
        unsafe_allow_html=True,
    )
    st.metric("Your current target", f"{int(target):,} views")
    delta_to_stretch = stretch_goal - target
    if delta_to_stretch > 0:
        st.caption(f"That's {delta_to_stretch:,.0f} more views than your current target.")

st.divider()

# ── Achievement over time ─────────────────────────────────────────────────────
st.subheader("Goal Achievement Over Time")
df_t = df.copy()
df_t["month"] = df_t["date"].dt.to_period("M").astype(str)
monthly = (
    df_t.groupby("month")
    .apply(lambda g: pd.Series({
        "total":     len(g),
        "hits":      (g["views"] >= target).sum(),
        "rate_pct":  (g["views"] >= target).mean() * 100,
    }))
    .reset_index()
)

fig_time = px.bar(
    monthly, x="month", y="rate_pct",
    color="rate_pct",
    color_continuous_scale=["#ef476f", "#ffd166", "#06d6a0"],
    range_color=[0, 100],
    labels={"rate_pct": "Achievement Rate (%)", "month": ""},
    title=f"% Posts Hitting {int(target):,} Views — Monthly",
)
fig_time.add_hline(y=50, line_dash="dash", line_color="#6c757d",
                   annotation_text="50%", annotation_position="right")
fig_time.update_layout(height=320, coloraxis_showscale=False)
st.plotly_chart(fig_time, use_container_width=True)

st.divider()

# ── By content type ───────────────────────────────────────────────────────────
st.subheader("Achievement Rate by Content Type")
ct_achieve = (
    df_full.groupby("content_type")
    .apply(lambda g: pd.Series({
        "total_posts": len(g),
        "goal_hits":   (g["views"] >= target).sum(),
        "rate_pct":    round((g["views"] >= target).mean() * 100, 1),
        "mean_views":  round(g["views"].mean(), 0),
    }))
    .reset_index()
    .sort_values("rate_pct", ascending=False)
)

col_ct1, col_ct2 = st.columns(2)
with col_ct1:
    fig_ct = px.bar(
        ct_achieve, x="content_type", y="rate_pct",
        color="rate_pct", color_continuous_scale=["#ef476f", "#ffd166", "#06d6a0"],
        range_color=[0, 100],
        labels={"rate_pct": "Achievement Rate (%)", "content_type": ""},
        title="Goal Achievement Rate by Type",
    )
    fig_ct.add_hline(y=achieve_rate, line_dash="dash", line_color="#4361ee",
                     annotation_text="Overall", annotation_position="right")
    fig_ct.update_layout(height=300, coloraxis_showscale=False)
    st.plotly_chart(fig_ct, use_container_width=True)

with col_ct2:
    st.dataframe(
        ct_achieve.rename(columns={
            "content_type": "Type", "total_posts": "Posts",
            "goal_hits": "Goal Hits", "rate_pct": "Achievement %", "mean_views": "Avg Views",
        }).style.format({"Achievement %": "{:.1f}%", "Avg Views": "{:,.0f}"}),
        use_container_width=True, hide_index=True,
    )

# ── What it takes ─────────────────────────────────────────────────────────────
st.divider()
st.subheader("What It Takes")
try:
    recs = get_recommendations(df_full)
    best_ct  = recs["best_content_type"]
    best_hr  = recs["best_hour"]
    best_day = recs["best_day"]
    best_v   = recs["best_content_mean_views"]
    st.success(
        f"📌 To consistently hit **{int(target):,}** views, your data suggests posting a "
        f"**{best_ct}** at **{best_hr:02d}:00** on **{best_day}** — "
        f"that combination averages **{best_v:,.0f}** views historically."
    )
except Exception:
    pass
