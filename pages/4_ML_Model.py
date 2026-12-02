import calendar
from datetime import date, datetime

import pandas as pd
import streamlit as st

from src.session import setup_sidebar

df = setup_sidebar()

st.markdown(
    "<div class='ph'><h1 class='ph-title'>Content Calendar</h1>"
    "<p class='ph-sub'>Browse your posting history month by month</p></div>",
    unsafe_allow_html=True,
)

if df is None or df.empty:
    st.info("No data loaded yet. Paste a social media URL in the sidebar to get started.")
    st.stop()

# ── Prepare data ──────────────────────────────────────────────────────────────
df["_date"] = pd.to_datetime(df["date"], errors="coerce")
df = df.dropna(subset=["_date"])
df["_year"]  = df["_date"].dt.year
df["_month"] = df["_date"].dt.month
df["_day"]   = df["_date"].dt.day

CT_COLORS = {"Reel": "#4361EE", "Image": "#0D9488", "Carousel": "#F59E0B", "Video": "#F72585"}

min_date = df["_date"].min()
max_date = df["_date"].max()

if "cal_year" not in st.session_state:
    st.session_state["cal_year"]  = max_date.year
if "cal_month" not in st.session_state:
    st.session_state["cal_month"] = max_date.month

# ── Month navigation bar ──────────────────────────────────────────────────────
st.markdown(
    "<div style='background:#FFFFFF;border:1px solid #E5E7EB;border-radius:12px;"
    "padding:14px 20px;margin-bottom:16px;display:flex;align-items:center;"
    "justify-content:space-between;'>",
    unsafe_allow_html=True,
)

col_prev, col_title, col_next = st.columns([1, 5, 1])

with col_prev:
    if st.button("← Prev", use_container_width=True):
        m, y = st.session_state["cal_month"], st.session_state["cal_year"]
        m -= 1
        if m < 1:
            m, y = 12, y - 1
        st.session_state["cal_month"], st.session_state["cal_year"] = m, y
        st.rerun()

with col_title:
    month_name = datetime(
        st.session_state["cal_year"], st.session_state["cal_month"], 1
    ).strftime("%B %Y")
    st.markdown(
        f"<div style='text-align:center;font-size:1.3rem;font-weight:800;"
        f"color:#1F2937;padding:4px 0;'>{month_name}</div>",
        unsafe_allow_html=True,
    )

with col_next:
    if st.button("Next →", use_container_width=True):
        m, y = st.session_state["cal_month"], st.session_state["cal_year"]
        m += 1
        if m > 12:
            m, y = 1, y + 1
        st.session_state["cal_month"], st.session_state["cal_year"] = m, y
        st.rerun()

st.markdown("</div>", unsafe_allow_html=True)

cur_year  = st.session_state["cal_year"]
cur_month = st.session_state["cal_month"]

month_df  = df[(df["_year"] == cur_year) & (df["_month"] == cur_month)]

day_posts = {}
for day_num, grp in month_df.groupby("_day"):
    day_posts[day_num] = grp[["content_type", "views"]].to_dict("records")

# ── Summary KPI strip ─────────────────────────────────────────────────────────
total_posts = len(month_df)
total_views = int(month_df["views"].sum()) if total_posts else 0
active_days = month_df["_day"].nunique()
best_ct     = (
    month_df.groupby("content_type")["views"].mean().idxmax()
    if total_posts else "—"
)
best_ct_clr = CT_COLORS.get(best_ct, "#6C4CF1")

kpi_items = [
    (f"{total_posts:,}",   "Posts",        "#6C4CF1", "#EDE9FE"),
    (f"{total_views:,}",   "Total Views",  "#0D9488", "#D1FAE5"),
    (f"{active_days}",     "Active Days",  "#F59E0B", "#FEF3C7"),
    (best_ct,              "Top Type",     best_ct_clr, "#F3F4F6"),
]

k1, k2, k3, k4 = st.columns(4, gap="small")
for col, (val, lbl, fg, bg) in zip([k1, k2, k3, k4], kpi_items):
    col.markdown(
        f"<div style='background:#FFFFFF;border:1px solid #E5E7EB;border-radius:12px;"
        f"padding:16px 18px;text-align:center;'>"
        f"<div style='font-size:1.4rem;font-weight:800;color:{fg};'>{val}</div>"
        f"<div style='font-size:0.75rem;font-weight:600;color:#6B7280;"
        f"text-transform:uppercase;letter-spacing:0.05em;margin-top:4px;'>{lbl}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

# ── Day-of-week header ────────────────────────────────────────────────────────
day_headers = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
hdr_cols = st.columns(7, gap="small")
for i, dh in enumerate(day_headers):
    is_weekend = dh in ("Sat", "Sun")
    color = "#4361EE" if is_weekend else "#9CA3AF"
    hdr_cols[i].markdown(
        f"<div style='text-align:center;font-weight:700;font-size:0.82rem;"
        f"color:{color};padding:6px 0 4px;'>{dh}</div>",
        unsafe_allow_html=True,
    )

# ── Calendar grid ─────────────────────────────────────────────────────────────
cal = calendar.monthcalendar(cur_year, cur_month)

for week in cal:
    week_cols = st.columns(7, gap="small")
    for col_idx, day_num in enumerate(week):
        with week_cols[col_idx]:
            if day_num == 0:
                st.markdown(
                    "<div style='min-height:90px;border-radius:10px;"
                    "background:#F9FAFB;border:1px solid #F3F4F6;'></div>",
                    unsafe_allow_html=True,
                )
                continue

            posts_today = day_posts.get(day_num, [])
            is_today    = (date.today() == date(cur_year, cur_month, day_num))

            num_color = "#4361EE" if is_today else "#1F2937"
            num_bg    = "#EEF2FF" if is_today else "transparent"
            border    = "border:2px solid #4361EE;" if is_today else "border:1px solid #E5E7EB;"
            bg        = "#EEF2FF" if is_today else "#FFFFFF"

            dots = ""
            for p in posts_today[:6]:
                clr = CT_COLORS.get(p["content_type"], "#6B7280")
                dots += (
                    f"<span style='display:inline-block;width:8px;height:8px;"
                    f"border-radius:50%;background:{clr};margin:1px;'></span>"
                )
            if len(posts_today) > 6:
                dots += (
                    f"<span style='font-size:0.6rem;color:#9CA3AF;"
                    f"vertical-align:middle;'>+{len(posts_today)-6}</span>"
                )

            count_badge = ""
            if posts_today:
                count_badge = (
                    f"<div style='font-size:0.68rem;color:#6B7280;margin-top:3px;'>"
                    f"{len(posts_today)} post{'s' if len(posts_today) > 1 else ''}</div>"
                )

            st.markdown(
                f"<div style='min-height:90px;border-radius:10px;background:{bg};"
                f"{border}padding:8px 9px;'>"
                f"<div style='display:inline-block;background:{num_bg};"
                f"border-radius:6px;padding:1px 6px;font-size:0.82rem;"
                f"font-weight:700;color:{num_color};'>{day_num}</div>"
                f"<div style='margin-top:6px;line-height:1.6;'>{dots}</div>"
                f"{count_badge}"
                f"</div>",
                unsafe_allow_html=True,
            )

# ── Legend ────────────────────────────────────────────────────────────────────
legend_parts = "".join(
    f"<span style='display:inline-flex;align-items:center;gap:6px;"
    f"font-size:0.82rem;color:#374151;'>"
    f"<span style='width:10px;height:10px;border-radius:50%;"
    f"background:{clr};flex-shrink:0;'></span>{ct}</span>"
    for ct, clr in CT_COLORS.items()
)
st.markdown(
    f"<div style='display:flex;gap:20px;flex-wrap:wrap;align-items:center;"
    f"margin-top:10px;padding:10px 0;border-top:1px solid #E5E7EB;'>{legend_parts}</div>",
    unsafe_allow_html=True,
)

# ── Posts table ───────────────────────────────────────────────────────────────
st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
if total_posts > 0:
    with st.expander(f"All {total_posts} posts in {month_name}", expanded=False):
        display_df = month_df[[
            "_date", "content_type", "posting_hour",
            "caption_length", "hashtags_count", "views",
        ]].copy()
        display_df.columns = ["Date", "Type", "Hour", "Caption Length", "Hashtags", "Views"]
        display_df = display_df.sort_values("Date", ascending=False)
        display_df["Date"]  = display_df["Date"].dt.strftime("%d %b %Y")
        display_df["Views"] = display_df["Views"].apply(lambda x: f"{x:,}")
        st.dataframe(display_df, use_container_width=True, hide_index=True)
else:
    st.info("No posts found for this month. Use the arrows above to navigate to a month with data.")
