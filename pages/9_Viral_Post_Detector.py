import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.session import setup_sidebar

df = setup_sidebar()

st.markdown("<div class='ph'><h1 class='ph-title'>Viral Post Detector</h1>"
            "<p class='ph-sub'>Identify your breakout posts and discover what made them go viral</p></div>",
            unsafe_allow_html=True)

if df is None or df.empty:
    st.warning("No data available.")
    st.stop()

# ── Thresholds ────────────────────────────────────────────────────────────────
mean_v = float(df["views"].mean())
std_v  = float(df["views"].std())
viral_thresh  = mean_v + 2 * std_v
strong_thresh = mean_v + 1 * std_v

df2 = df.copy()
df2["tier"] = "Normal"
df2.loc[df2["views"] > strong_thresh, "tier"] = "Strong 💪"
df2.loc[df2["views"] > viral_thresh,  "tier"] = "Viral 🚀"

viral_df  = df2[df2["tier"] == "Viral 🚀"]
strong_df = df2[df2["tier"] == "Strong 💪"]
viral_rate = len(viral_df) / len(df2) * 100 if len(df2) > 0 else 0.0

# ── Summary metrics ───────────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Posts",   f"{len(df2):,}")
c2.metric("Viral Posts 🚀", f"{len(viral_df):,}", help=f"> {viral_thresh:,.0f} views (mean + 2σ)")
c3.metric("Strong Posts 💪", f"{len(strong_df):,}", help=f"> {strong_thresh:,.0f} views (mean + 1σ)")
c4.metric("Viral Rate",    f"{viral_rate:.1f}%")

st.divider()

tab_list, tab_pattern, tab_dist = st.tabs(["Viral Posts", "Pattern Analysis", "Distribution"])

# ── Tab 1: Viral Posts list ───────────────────────────────────────────────────
with tab_list:
    if viral_df.empty:
        st.info("No viral posts found in the current dataset (none exceed mean + 2σ).")
        st.write(f"Viral threshold: **{viral_thresh:,.0f}** views — your highest post: "
                 f"**{int(df['views'].max()):,}** views")
    else:
        cols_show = ["date", "content_type", "posting_hour", "day_of_week", "views", "likes"]
        if "engagement_rate" in viral_df.columns:
            cols_show.append("engagement_rate")
        avail = [c for c in cols_show if c in viral_df.columns]
        st.subheader(f"{len(viral_df)} Viral Posts")
        fmt = {"views": "{:,}", "likes": "{:,}"}
        if "engagement_rate" in avail:
            fmt["engagement_rate"] = "{:.2%}"
        st.dataframe(
            viral_df[avail].sort_values("views", ascending=False)
            .reset_index(drop=True)
            .style.format(fmt),
            use_container_width=True, hide_index=True,
        )

# ── Tab 2: Pattern Analysis ───────────────────────────────────────────────────
with tab_pattern:
    if viral_df.empty:
        st.info("No viral posts to analyse.")
    else:
        st.subheader("Common Traits of Your Viral Posts")

        mode_ct  = viral_df["content_type"].mode().iloc[0] if not viral_df.empty else "—"
        mode_dow = viral_df["day_of_week"].mode().iloc[0]  if not viral_df.empty else "—"
        med_hr   = int(viral_df["posting_hour"].median())  if not viral_df.empty else 0

        m1, m2, m3 = st.columns(3)
        m1.metric("Most Common Type",    mode_ct)
        m2.metric("Most Common Day",     mode_dow)
        m3.metric("Median Posting Hour", f"{med_hr:02d}:00")

        col_l, col_r = st.columns(2)
        with col_l:
            ct_counts = viral_df["content_type"].value_counts().reset_index()
            ct_counts.columns = ["content_type", "count"]
            fig1 = px.bar(
                ct_counts, x="content_type", y="count",
                color="content_type",
                color_discrete_sequence=px.colors.qualitative.Set2,
                labels={"content_type": "Content Type", "count": "Viral Posts"},
                title="Content Type in Viral Posts",
            )
            fig1.update_layout(showlegend=False, height=300)
            st.plotly_chart(fig1, use_container_width=True)

        with col_r:
            hr_counts = viral_df["posting_hour"].value_counts().reset_index()
            hr_counts.columns = ["posting_hour", "count"]
            fig2 = px.bar(
                hr_counts.sort_values("posting_hour"), x="posting_hour", y="count",
                labels={"posting_hour": "Hour (0–23)", "count": "Viral Posts"},
                color_discrete_sequence=["#f77f00"],
                title="Posting Hour of Viral Posts",
            )
            fig2.update_layout(height=300)
            st.plotly_chart(fig2, use_container_width=True)

        dow_counts = viral_df["day_of_week"].value_counts().reset_index()
        dow_counts.columns = ["day_of_week", "count"]
        fig3 = px.bar(
            dow_counts, x="day_of_week", y="count",
            color="day_of_week",
            color_discrete_sequence=px.colors.qualitative.Pastel,
            labels={"day_of_week": "Day", "count": "Viral Posts"},
            title="Day of Week of Viral Posts",
        )
        fig3.update_layout(showlegend=False, height=280)
        st.plotly_chart(fig3, use_container_width=True)

# ── Tab 3: Distribution ───────────────────────────────────────────────────────
with tab_dist:
    st.subheader("Views Distribution with Performance Zones")

    fig4 = px.histogram(
        df2, x="views", nbins=50,
        color="tier",
        color_discrete_map={
            "Normal":    "#4cc9f0",
            "Strong 💪": "#f77f00",
            "Viral 🚀":  "#ef476f",
        },
        labels={"views": "Views", "tier": "Tier"},
        title="Views Distribution by Performance Tier",
        barmode="overlay",
        opacity=0.75,
    )
    fig4.add_vline(
        x=strong_thresh, line_dash="dash", line_color="#f77f00",
        annotation_text=f"Strong ({strong_thresh:,.0f})",
        annotation_position="top right",
    )
    fig4.add_vline(
        x=viral_thresh, line_dash="dash", line_color="#ef476f",
        annotation_text=f"Viral ({viral_thresh:,.0f})",
        annotation_position="top right",
    )
    fig4.add_vline(
        x=mean_v, line_dash="dot", line_color="#6c757d",
        annotation_text=f"Mean ({mean_v:,.0f})",
        annotation_position="bottom right",
    )
    fig4.update_layout(height=400)
    st.plotly_chart(fig4, use_container_width=True)

    st.caption(
        f"Mean: **{mean_v:,.0f}** views &nbsp;·&nbsp; "
        f"Strong threshold (mean+1σ): **{strong_thresh:,.0f}** &nbsp;·&nbsp; "
        f"Viral threshold (mean+2σ): **{viral_thresh:,.0f}**"
    )
