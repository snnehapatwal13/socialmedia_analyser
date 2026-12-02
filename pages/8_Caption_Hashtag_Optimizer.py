import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.session import setup_sidebar

df = setup_sidebar()

st.markdown("<div class='ph'><h1 class='ph-title'>Caption & Hashtag Optimizer</h1>"
            "<p class='ph-sub'>Find the optimal caption length and hashtag count for maximum views</p></div>",
            unsafe_allow_html=True)

if df is None or df.empty:
    st.warning("No data available.")
    st.stop()

tab_cap, tab_hash = st.tabs(["Caption Length", "Hashtag Count"])

# ── Tab 1: Caption Length ─────────────────────────────────────────────────────
with tab_cap:
    df2 = df.copy()
    cap_bins   = [0, 200, 500, 1000, 1500, 2201]
    cap_labels = ["0–200", "201–500", "501–1000", "1001–1500", "1500+"]
    df2["caption_bin"] = pd.cut(
        df2["caption_length"], bins=cap_bins, labels=cap_labels, right=True
    )

    bin_stats = (
        df2.groupby("caption_bin", observed=True)["views"]
        .agg(post_count="count", mean_views="mean", median_views="median")
        .reset_index()
        .rename(columns={"caption_bin": "Caption Range"})
    )
    bin_stats = bin_stats[bin_stats["post_count"] > 0]

    best_idx  = bin_stats["mean_views"].idxmax()
    best_label = str(bin_stats.loc[best_idx, "Caption Range"])
    best_views = float(bin_stats.loc[best_idx, "mean_views"])

    st.info(
        f"📌 Posts with caption length **{best_label}** characters get the highest "
        f"average views ({best_views:,.0f})."
    )

    col_l, col_r = st.columns(2)
    with col_l:
        fig = px.bar(
            bin_stats, x="Caption Range", y="mean_views",
            color="mean_views", color_continuous_scale="Blues",
            labels={"mean_views": "Mean Views", "Caption Range": ""},
            title="Mean Views by Caption Length Range",
        )
        fig.update_layout(height=320, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    with col_r:
        fig2 = px.bar(
            bin_stats, x="Caption Range", y="median_views",
            color="median_views", color_continuous_scale="Greens",
            labels={"median_views": "Median Views", "Caption Range": ""},
            title="Median Views by Caption Length Range",
        )
        fig2.update_layout(height=320, coloraxis_showscale=False)
        st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Caption Length Breakdown Table")

    def _highlight_best(row):
        if row["Caption Range"] == best_label:
            return ["background-color: #d4edda"] * len(row)
        return [""] * len(row)

    st.dataframe(
        bin_stats.style
        .apply(_highlight_best, axis=1)
        .format({"mean_views": "{:,.0f}", "median_views": "{:,.0f}"}),
        use_container_width=True, hide_index=True,
    )

    st.subheader("Caption Length vs Views (scatter)")
    fig3 = px.scatter(
        df2, x="caption_length", y="views",
        color="content_type", opacity=0.4,
        color_discrete_sequence=px.colors.qualitative.Set2,
        labels={"caption_length": "Caption Length (chars)", "views": "Views",
                "content_type": "Type"},
        title="Caption Length vs Views by Content Type",
    )
    fig3.update_layout(height=350)
    st.plotly_chart(fig3, use_container_width=True)

# ── Tab 2: Hashtag Count ──────────────────────────────────────────────────────
with tab_hash:
    df3 = df.copy()
    hash_bins   = [0, 5, 10, 15, 20, 31]
    hash_labels = ["0–5", "6–10", "11–15", "16–20", "21–30"]
    df3["hashtag_bin"] = pd.cut(
        df3["hashtags_count"], bins=hash_bins, labels=hash_labels,
        right=True, include_lowest=True,
    )

    hbin_stats = (
        df3.groupby("hashtag_bin", observed=True)["views"]
        .agg(post_count="count", mean_views="mean", median_views="median")
        .reset_index()
        .rename(columns={"hashtag_bin": "Hashtag Range"})
    )
    hbin_stats = hbin_stats[hbin_stats["post_count"] > 0]

    best_h_idx    = hbin_stats["mean_views"].idxmax()
    best_h_label  = str(hbin_stats.loc[best_h_idx, "Hashtag Range"])
    best_h_views  = float(hbin_stats.loc[best_h_idx, "mean_views"])

    st.info(
        f"📌 Posts with **{best_h_label}** hashtags get the highest average views "
        f"({best_h_views:,.0f})."
    )

    col_a, col_b = st.columns(2)
    with col_a:
        fig4 = px.bar(
            hbin_stats, x="Hashtag Range", y="mean_views",
            color="mean_views", color_continuous_scale="Oranges",
            labels={"mean_views": "Mean Views", "Hashtag Range": ""},
            title="Mean Views by Hashtag Count Range",
        )
        fig4.update_layout(height=320, coloraxis_showscale=False)
        st.plotly_chart(fig4, use_container_width=True)

    with col_b:
        fig5 = px.bar(
            hbin_stats, x="Hashtag Range", y="post_count",
            labels={"post_count": "# Posts", "Hashtag Range": ""},
            color_discrete_sequence=["#74c69d"],
            title="Post Count by Hashtag Range",
        )
        fig5.update_layout(height=320)
        st.plotly_chart(fig5, use_container_width=True)

    st.subheader("Hashtag Count Breakdown Table")

    def _highlight_best_h(row):
        if row["Hashtag Range"] == best_h_label:
            return ["background-color: #d4edda"] * len(row)
        return [""] * len(row)

    st.dataframe(
        hbin_stats.style
        .apply(_highlight_best_h, axis=1)
        .format({"mean_views": "{:,.0f}", "median_views": "{:,.0f}"}),
        use_container_width=True, hide_index=True,
    )

    st.subheader("Hashtag Count vs Views (scatter)")
    fig6 = px.scatter(
        df3, x="hashtags_count", y="views",
        color="content_type", opacity=0.4,
        color_discrete_sequence=px.colors.qualitative.Set2,
        labels={"hashtags_count": "Hashtag Count", "views": "Views",
                "content_type": "Type"},
        title="Hashtag Count vs Views by Content Type",
    )
    fig6.update_layout(height=340)
    st.plotly_chart(fig6, use_container_width=True)
