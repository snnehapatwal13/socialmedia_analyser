import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.analytics import content_type_stats, correlation_matrix, top_posts
from src.session import setup_sidebar

df = setup_sidebar()

st.markdown("<div class='ph'><h1 class='ph-title'>Content Analytics</h1>"
            "<p class='ph-sub'>Deep-dive into how different content formats perform on your account</p></div>",
            unsafe_allow_html=True)

if df is None or df.empty:
    st.warning("No data available.")
    st.stop()

ct = content_type_stats(df)
content_types = sorted(df["content_type"].unique())

tab_views, tab_dist, tab_engage, tab_top = st.tabs(
    ["Views Performance", "Distribution", "Engagement", "Top Posts per Type"]
)

# ── Tab 1: Views Performance ──────────────────────────────────────────────────
with tab_views:
    col_l, col_r = st.columns(2)
    with col_l:
        fig = px.bar(
            ct, x="content_type", y="mean_views",
            color="content_type",
            color_discrete_sequence=px.colors.qualitative.Set2,
            labels={"mean_views": "Mean Views", "content_type": ""},
            title="Mean Views",
        )
        fig.update_layout(showlegend=False, height=320)
        st.plotly_chart(fig, use_container_width=True)

    with col_r:
        fig2 = px.bar(
            ct, x="content_type", y="median_views",
            color="content_type",
            color_discrete_sequence=px.colors.qualitative.Pastel,
            labels={"median_views": "Median Views", "content_type": ""},
            title="Median Views",
        )
        fig2.update_layout(showlegend=False, height=320)
        st.plotly_chart(fig2, use_container_width=True)

    fig3 = px.bar(
        ct, x="content_type", y="total_views",
        color="content_type",
        color_discrete_sequence=px.colors.qualitative.Set1,
        labels={"total_views": "Total Views", "content_type": ""},
        title="Total Views",
        text="post_count",
    )
    fig3.update_traces(texttemplate="%{text} posts", textposition="outside")
    fig3.update_layout(showlegend=False, height=300)
    st.plotly_chart(fig3, use_container_width=True)

    # Correlation with views
    st.markdown("---")
    st.subheader("Correlation with Views")
    corr = df[["posting_hour", "caption_length", "hashtags_count", "views"]].corr()
    view_corr = corr["views"].drop("views").reset_index()
    view_corr.columns = ["feature", "correlation"]
    view_corr["abs"] = view_corr["correlation"].abs()
    view_corr = view_corr.sort_values("abs", ascending=True)
    colors = ["#ef476f" if v < 0 else "#06d6a0" for v in view_corr["correlation"]]
    fig_corr = go.Figure(go.Bar(
        x=view_corr["correlation"], y=view_corr["feature"],
        orientation="h", marker_color=colors,
        text=view_corr["correlation"].apply(lambda x: f"{x:.3f}"),
        textposition="outside",
    ))
    fig_corr.update_layout(height=200, xaxis_range=[-1, 1],
                           xaxis_title="Pearson r", yaxis_title="",
                           margin=dict(t=10))
    st.plotly_chart(fig_corr, use_container_width=True)
    st.caption("Correlation of pre-publication features with views. "
               "Green = positive, red = negative.")

# ── Tab 2: Distribution ───────────────────────────────────────────────────────
with tab_dist:
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Box Plot — Views")
        fig4 = px.box(
            df, x="content_type", y="views",
            color="content_type",
            color_discrete_sequence=px.colors.qualitative.Set2,
            labels={"views": "Views", "content_type": ""},
            points="outliers",
        )
        fig4.update_layout(showlegend=False, height=380)
        st.plotly_chart(fig4, use_container_width=True)

    with col_b:
        st.subheader("Violin Plot — Views")
        fig5 = px.violin(
            df, x="content_type", y="views",
            color="content_type",
            color_discrete_sequence=px.colors.qualitative.Pastel,
            box=True, points="outliers",
            labels={"views": "Views", "content_type": ""},
        )
        fig5.update_layout(showlegend=False, height=380)
        st.plotly_chart(fig5, use_container_width=True)

    st.subheader("Summary Table")
    st.dataframe(
        ct.rename(columns={
            "content_type": "Type", "post_count": "Posts",
            "mean_views": "Mean Views", "median_views": "Median Views",
            "total_views": "Total Views", "mean_likes": "Mean Likes",
            "mean_comments": "Mean Comments",
        }).style.format({
            "Mean Views": "{:,.0f}", "Median Views": "{:,.0f}",
            "Total Views": "{:,.0f}", "Mean Likes": "{:,.0f}",
            "Mean Comments": "{:,.0f}",
        }),
        use_container_width=True,
        hide_index=True,
    )

# ── Tab 3: Engagement ─────────────────────────────────────────────────────────
with tab_engage:
    import pandas as pd
    engagement_cols = ["likes", "comments", "shares", "saves"]
    eng_data = []
    for col in engagement_cols:
        grp = df.groupby("content_type")[col].mean().reset_index()
        grp.columns = ["content_type", "mean_value"]
        grp["metric"] = col.title()
        eng_data.append(grp)
    eng_df = pd.concat(eng_data, ignore_index=True)

    fig6 = px.bar(
        eng_df, x="content_type", y="mean_value", color="metric",
        barmode="group",
        color_discrete_sequence=px.colors.qualitative.Set2,
        labels={"mean_value": "Mean Count", "content_type": "", "metric": ""},
        title="Mean Engagement Metrics by Content Type",
    )
    fig6.update_layout(height=350, legend=dict(orientation="h", y=1.05))
    st.plotly_chart(fig6, use_container_width=True)

    if "engagement_rate" in df.columns:
        col_e1, col_e2 = st.columns(2)
        with col_e1:
            fig7 = px.violin(
                df, x="content_type", y="engagement_rate",
                color="content_type",
                color_discrete_sequence=px.colors.qualitative.Set3,
                box=True, points=False,
                labels={"engagement_rate": "Engagement Rate", "content_type": ""},
                title="Engagement Rate Distribution",
            )
            fig7.update_layout(showlegend=False, height=350)
            st.plotly_chart(fig7, use_container_width=True)

        with col_e2:
            er_stats = df.groupby("content_type")["engagement_rate"].mean().reset_index()
            er_stats.columns = ["content_type", "mean_er"]
            er_stats = er_stats.sort_values("mean_er", ascending=False)
            fig8 = px.bar(
                er_stats, x="content_type", y="mean_er",
                color="content_type",
                color_discrete_sequence=px.colors.qualitative.Set2,
                labels={"mean_er": "Avg Engagement Rate", "content_type": ""},
                title="Mean Engagement Rate",
            )
            fig8.update_layout(showlegend=False, height=350)
            st.plotly_chart(fig8, use_container_width=True)

# ── Tab 4: Top Posts per Type ─────────────────────────────────────────────────
with tab_top:
    st.subheader("Top 3 Posts per Content Type")
    cols_show = ["date", "content_type", "posting_hour", "day_of_week", "views", "likes"]
    cols_show = [c for c in cols_show if c in df.columns]
    for ct_name in content_types:
        sub = df[df["content_type"] == ct_name].nlargest(3, "views")[cols_show]
        with st.expander(f"**{ct_name}** — top 3 posts"):
            st.dataframe(
                sub.style.format({"views": "{:,}", "likes": "{:,}"}),
                use_container_width=True, hide_index=True,
            )
