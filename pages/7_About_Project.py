import streamlit as st

from src.session import setup_sidebar

setup_sidebar()

st.markdown(
    "<div class='ph'>"
    "<h1 class='ph-title'>About This App</h1>"
    "<p class='ph-sub'>Social Media Performance Analyser — what it does, how it works, and how to use it</p>"
    "</div>",
    unsafe_allow_html=True,
)

# ── What it is ─────────────────────────────────────────────────────────────────
st.markdown(
    "<div class='chart-card'>"
    "<div class='chart-card-title'>What is Social Media Performance Analyser?</div>"
    "<div class='chart-card-sub'></div>"
    "<p style='font-size:0.95rem;color:#374151;line-height:1.7;margin:0;'>"
    "A browser-based analytics platform that turns your social media post history into "
    "actionable insights. Paste any Instagram, TikTok, YouTube, or Twitter/X profile link "
    "and get a full performance breakdown — which content type performs best, when to post, "
    "how to write captions, and an ML-powered estimate of how many views your next post will get "
    "before you even publish it."
    "</p>"
    "</div>",
    unsafe_allow_html=True,
)

# ── 3 feature cards ────────────────────────────────────────────────────────────
c1, c2, c3 = st.columns(3, gap="small")

with c1:
    st.markdown(
        "<div class='rec-card'>"
        "<div class='rec-card-label'>Descriptive Analytics</div>"
        "<div class='rec-card-value' style='font-size:1.05rem;'>What worked</div>"
        "<div class='rec-card-sub' style='margin-top:8px;line-height:1.6;'>"
        "KPI cards, monthly trends, content type breakdowns, timing heatmaps, "
        "and top-performing posts — all from your actual data."
        "</div></div>",
        unsafe_allow_html=True,
    )
with c2:
    st.markdown(
        "<div class='rec-card'>"
        "<div class='rec-card-label'>Predictive Analytics</div>"
        "<div class='rec-card-value' style='font-size:1.05rem;'>What will work</div>"
        "<div class='rec-card-sub' style='margin-top:8px;line-height:1.6;'>"
        "Two ML models (Linear Regression + Random Forest) estimate view counts "
        "from pre-publication attributes: content type, timing, caption length, hashtags."
        "</div></div>",
        unsafe_allow_html=True,
    )
with c3:
    st.markdown(
        "<div class='rec-card'>"
        "<div class='rec-card-label'>Decision Support</div>"
        "<div class='rec-card-value' style='font-size:1.05rem;'>What to do next</div>"
        "<div class='rec-card-sub' style='margin-top:8px;line-height:1.6;'>"
        "Data-backed recommendations for best posting time, optimal content format, "
        "caption length, hashtag count, and 7-day content planning."
        "</div></div>",
        unsafe_allow_html=True,
    )

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

# ── How to use ─────────────────────────────────────────────────────────────────
st.markdown(
    "<div class='chart-card'>"
    "<div class='chart-card-title'>How to Use</div>"
    "<div class='chart-card-sub'>Follow these steps to get the most out of the app</div>",
    unsafe_allow_html=True,
)

steps = [
    ("Paste a profile link", "Enter any social media URL in the sidebar and click Analyse Profile. The app generates a realistic dataset for that handle."),
    ("Explore the Dashboard", "Get an instant overview — total posts, views, engagement rate, content type breakdown, and your top 10 posts."),
    ("Dig into Analytics", "Use Content Analytics and Time Analytics to find which formats and time slots historically perform best."),
    ("Run ML Predictions", "Go to Predict Performance, fill in your planned post attributes, and get an estimated view count before publishing."),
    ("Follow Recommendations", "The Recommendations page surfaces your best content type, optimal posting window, and best day — all from your data."),
    ("Plan Ahead", "Use the 7-Day Planner to build a data-backed posting schedule, or Batch Predict to evaluate multiple post ideas at once."),
]

for i, (title, desc) in enumerate(steps):
    num_color = "#6C4CF1" if i == 0 else ("#10B981" if i < 3 else "#F59E0B")
    st.markdown(
        f"<div style='display:flex;gap:14px;align-items:flex-start;padding:10px 0;"
        f"border-bottom:1px solid #F3F4F6;'>"
        f"<div style='width:28px;height:28px;border-radius:8px;background:{num_color}1a;"
        f"color:{num_color};font-weight:800;font-size:0.8rem;"
        f"display:flex;align-items:center;justify-content:center;flex-shrink:0;'>{i+1}</div>"
        f"<div><div style='font-size:0.9rem;font-weight:700;color:#1F2937;margin-bottom:3px;'>{title}</div>"
        f"<div style='font-size:0.83rem;color:#6B7280;line-height:1.5;'>{desc}</div></div></div>",
        unsafe_allow_html=True,
    )

st.markdown("</div>", unsafe_allow_html=True)

# ── Tech + data note ───────────────────────────────────────────────────────────
col_t, col_d = st.columns(2, gap="small")

with col_t:
    st.markdown(
        "<div class='chart-card'>"
        "<div class='chart-card-title'>Technology</div>"
        "<div class='chart-card-sub'>Built with open-source tools</div>",
        unsafe_allow_html=True,
    )
    for lib, role in [
        ("Python 3.9",    "Core language"),
        ("Streamlit",     "Web application framework"),
        ("scikit-learn",  "ML models and preprocessing pipeline"),
        ("pandas / NumPy","Data processing and aggregation"),
        ("Plotly",        "Interactive charts"),
    ]:
        st.markdown(
            f"<div class='model-metric'>"
            f"<span class='model-metric-label'>{lib}</span>"
            f"<span class='model-metric-value' style='font-size:0.8rem;color:#6B7280;font-weight:500;'>{role}</span>"
            f"</div>",
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)

with col_d:
    st.markdown(
        "<div class='chart-card'>"
        "<div class='chart-card-title'>Data & Privacy</div>"
        "<div class='chart-card-sub'>How the app handles your data</div>",
        unsafe_allow_html=True,
    )
    for point, detail in [
        ("No real API calls",    "Profile data is simulated from the username — no real account access required."),
        ("Deterministic output", "The same URL always produces the same dataset, making results reproducible."),
        ("Local only",           "All data stays in your browser session. Nothing is sent to any server."),
        ("Sample included",      "A 2,000-post synthetic dataset loads automatically so you can explore immediately."),
    ]:
        st.markdown(
            f"<div style='padding:8px 0;border-bottom:1px solid #F3F4F6;'>"
            f"<div style='font-size:0.83rem;font-weight:700;color:#1F2937;'>{point}</div>"
            f"<div style='font-size:0.78rem;color:#6B7280;margin-top:2px;'>{detail}</div>"
            f"</div>",
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)

# ── Data dictionary ────────────────────────────────────────────────────────────
st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
st.markdown(
    "<div class='chart-card'>"
    "<div class='chart-card-title'>What data is generated?</div>"
    "<div class='chart-card-sub'>Every column in the dataset — what it means and where it comes from</div>",
    unsafe_allow_html=True,
)

fields = [
    ("date",            "Pre-publication", "#6C4CF1", "Timestamp of the post. Generated to span roughly the last 2 years at a realistic posting cadence for the platform."),
    ("content_type",    "Pre-publication", "#6C4CF1", "Format of the post: Reel, Image, Carousel, or Video. Distribution matches each platform's typical mix (e.g. Instagram skews Reels, YouTube skews Video)."),
    ("posting_hour",    "Pre-publication", "#6C4CF1", "Hour of day the post was published (0–23). Peaks are weighted toward engagement windows (morning, lunch, evening)."),
    ("day_of_week",     "Pre-publication", "#6C4CF1", "Day the post was published (0 = Monday … 6 = Sunday). Derived from the date column."),
    ("caption_length",  "Pre-publication", "#6C4CF1", "Number of characters in the caption. Generated per content-type norms (Reels tend to be shorter, Carousels longer)."),
    ("hashtags_count",  "Pre-publication", "#6C4CF1", "Number of hashtags used. Ranges from 0 to 30 depending on platform conventions."),
    ("views",           "Post-publication", "#F59E0B", "Total view count. The ML target — modelled as a log-normal variable influenced by content type, timing, and caption signals."),
    ("likes",           "Post-publication", "#F59E0B", "Like count. Generated as a fraction of views (like-rate varies by content type)."),
    ("comments",        "Post-publication", "#F59E0B", "Comment count. Smaller fraction of views; Carousels and Reels get more comments proportionally."),
    ("shares",          "Post-publication", "#F59E0B", "Share count. Reels and Videos get higher share rates than Images."),
    ("saves",           "Post-publication", "#F59E0B", "Save count. Carousels and educational content types attract more saves."),
    ("engagement_rate", "Computed",         "#10B981", "(likes + comments + shares + saves) ÷ views. Added by the app after loading; excluded from ML features to prevent data leakage."),
    ("like_rate",       "Computed",         "#10B981", "likes ÷ views. Derived column; also excluded from ML features."),
]

for col, kind, color, desc in fields:
    st.markdown(
        f"<div style='display:flex;gap:12px;align-items:flex-start;padding:9px 0;border-bottom:1px solid #F3F4F6;'>"
        f"<div style='min-width:130px;'>"
        f"<code style='font-size:0.8rem;background:#F3F4F6;padding:2px 6px;border-radius:4px;color:#1F2937;'>{col}</code>"
        f"<div style='margin-top:4px;font-size:0.7rem;font-weight:700;color:{color};'>{kind}</div>"
        f"</div>"
        f"<div style='font-size:0.82rem;color:#374151;line-height:1.55;'>{desc}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

st.markdown(
    "<div style='margin-top:10px;padding:10px 12px;background:#FEF3C7;border-radius:8px;"
    "font-size:0.8rem;color:#92400E;line-height:1.5;'>"
    "<b>Why pre-publication vs post-publication matters:</b> The ML predictor uses only pre-publication columns "
    "(content type, timing, caption length, hashtags) to estimate views — because those are the only things "
    "you know <em>before</em> you post. Post-publication columns (likes, comments, shares, saves, engagement_rate) "
    "are excluded from model features to prevent data leakage."
    "</div>",
    unsafe_allow_html=True,
)

st.markdown("</div>", unsafe_allow_html=True)
