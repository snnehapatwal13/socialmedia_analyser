import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.analytics import hour_stats, hour_dow_heatmap, weekday_stats
from src.session import setup_sidebar

df = setup_sidebar()

st.markdown("<div class='ph'><h1 class='ph-title'>Time Analytics</h1>"
            "<p class='ph-sub'>When your posts perform best — by posting hour, day of week, and combinations</p></div>",
            unsafe_allow_html=True)

if df is None or df.empty:
    st.warning("No data available.")
    st.stop()

tab_hr, tab_dow, tab_heat, tab_combo = st.tabs(
    ["Posting Hour", "Day of Week", "Heatmap", "Best Combinations"]
)

# ── Tab 1: Posting Hour ───────────────────────────────────────────────────────
with tab_hr:
    hr = hour_stats(df)
    best_hour = int(hr.loc[hr["mean_views"].idxmax(), "posting_hour"])
    st.info(
        f"🏆 **Peak hour in this dataset: {best_hour:02d}:00** — "
        f"avg {hr.loc[hr['posting_hour'] == best_hour, 'mean_views'].values[0]:,.0f} views"
    )

    col_l, col_r = st.columns(2)
    with col_l:
        fig = px.bar(
            hr, x="posting_hour", y="mean_views",
            color="mean_views", color_continuous_scale="Blues",
            labels={"mean_views": "Mean Views", "posting_hour": "Hour (0–23)"},
            title="Mean Views by Posting Hour",
        )
        fig.add_vline(x=best_hour, line_dash="dash", line_color="#ef476f",
                      annotation_text=f"Peak {best_hour:02d}:00",
                      annotation_position="top right")
        fig.update_layout(coloraxis_showscale=False, height=340)
        st.plotly_chart(fig, use_container_width=True)

    with col_r:
        fig2 = px.bar(
            hr, x="posting_hour", y="post_count",
            labels={"post_count": "# Posts", "posting_hour": "Hour (0–23)"},
            color_discrete_sequence=["#74c69d"],
            title="Post Count by Hour",
        )
        fig2.update_layout(height=340)
        st.plotly_chart(fig2, use_container_width=True)

    fig3 = go.Figure()
    fig3.add_trace(go.Scatter(
        x=hr["posting_hour"], y=hr["mean_views"],
        mode="lines+markers", name="Mean Views",
        line=dict(color="#4361ee", width=2.5), marker=dict(size=6),
    ))
    fig3.add_trace(go.Scatter(
        x=hr["posting_hour"], y=hr["median_views"],
        mode="lines+markers", name="Median Views",
        line=dict(color="#f77f00", dash="dash", width=2), marker=dict(size=5),
    ))
    fig3.add_vline(x=best_hour, line_dash="dot", line_color="#ef476f", opacity=0.6)
    fig3.update_layout(
        title="Mean vs Median Views by Hour",
        xaxis_title="Hour (0–23)", yaxis_title="Views",
        legend=dict(orientation="h"), height=320,
    )
    st.plotly_chart(fig3, use_container_width=True)

# ── Tab 2: Day of Week ────────────────────────────────────────────────────────
with tab_dow:
    dow = weekday_stats(df)
    col_a, col_b = st.columns(2)
    with col_a:
        fig4 = px.bar(
            dow, x="day_of_week", y="mean_views",
            color="mean_views", color_continuous_scale="Greens",
            labels={"mean_views": "Mean Views", "day_of_week": ""},
            title="Mean Views by Day of Week",
        )
        fig4.update_layout(coloraxis_showscale=False, height=340)
        st.plotly_chart(fig4, use_container_width=True)

    with col_b:
        fig5 = px.bar(
            dow, x="day_of_week", y="post_count",
            labels={"post_count": "# Posts", "day_of_week": ""},
            color_discrete_sequence=["#a8dadc"],
            title="Post Count by Day of Week",
        )
        fig5.update_layout(height=340)
        st.plotly_chart(fig5, use_container_width=True)

    best_dow = dow.loc[dow["mean_views"].idxmax(), "day_of_week"]
    st.success(
        f"🏆 **Best day: {best_dow}** — "
        f"avg {dow.loc[dow['day_of_week'] == best_dow, 'mean_views'].values[0]:,.0f} views"
    )

# ── Tab 3: Heatmap ────────────────────────────────────────────────────────────
with tab_heat:
    st.subheader("Mean Views — Day of Week × Posting Hour")
    pivot = hour_dow_heatmap(df)
    fig6 = px.imshow(
        pivot,
        labels={"x": "Hour (0–23)", "y": "Day of Week", "color": "Mean Views"},
        color_continuous_scale="YlOrRd",
        aspect="auto",
    )
    fig6.update_layout(height=360)
    st.plotly_chart(fig6, use_container_width=True)
    st.caption(
        "Each cell = mean views for posts on that day at that hour. "
        "Empty cells have no posts in the dataset."
    )

# ── Tab 4: Best Combinations ──────────────────────────────────────────────────
with tab_combo:
    st.subheader("Top 10 Combinations: Content Type × Day × Hour")
    combo = (
        df.groupby(["content_type", "day_of_week", "posting_hour"])["views"]
        .agg(mean_views="mean", post_count="count")
        .reset_index()
    )
    combo = combo[combo["post_count"] >= 2].sort_values("mean_views", ascending=False).head(10)

    if combo.empty:
        st.info("Not enough data per combination (need ≥ 2 posts per slot).")
    else:
        combo_display = combo.rename(columns={
            "content_type": "Type", "day_of_week": "Day",
            "posting_hour": "Hour", "mean_views": "Mean Views",
            "post_count": "Posts",
        })
        fig7 = px.bar(
            combo_display, y=combo_display.index.astype(str),
            x="Mean Views",
            orientation="h",
            color="Type",
            color_discrete_sequence=px.colors.qualitative.Set2,
            hover_data=["Day", "Hour", "Posts"],
            labels={"y": ""},
        )
        tick_labels = combo_display.apply(
            lambda r: f"{r['Type']} · {r['Day'][:3]} · {r['Hour']:02d}:00", axis=1
        ).tolist()
        fig7.update_layout(
            height=380, yaxis=dict(ticktext=tick_labels, tickvals=list(combo_display.index.astype(str))),
        )
        st.plotly_chart(fig7, use_container_width=True)

        st.dataframe(
            combo_display.style.format({"Mean Views": "{:,.0f}"}),
            use_container_width=True, hide_index=True,
        )
