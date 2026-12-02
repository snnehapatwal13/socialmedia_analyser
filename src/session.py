"""Shared sidebar + session-state helpers used by every page."""
from datetime import date
from typing import Optional

import pandas as pd
import streamlit as st

from src.styles import inject


def setup_sidebar() -> Optional[pd.DataFrame]:
    inject()

    with st.sidebar:
        # ── Brand ──────────────────────────────────────────────────────────
        st.markdown(
            "<div class='sidebar-brand'>"
            "<div class='sidebar-brand-logo'>SA</div>"
            "<div class='sidebar-brand-text'>"
            "<div class='sidebar-brand-name'>Social Analyser</div>"
            "<div class='sidebar-brand-sub'>ML-powered insights</div>"
            "</div></div>",
            unsafe_allow_html=True,
        )

        # ── Profile badge (when URL loaded) ───────────────────────────────
        profile = st.session_state.get("_profile_info")
        if profile:
            st.markdown(
                "<div class='sidebar-profile'>"
                f"<div class='sidebar-profile-icon'>{profile['icon']}</div>"
                "<div>"
                f"<div class='sidebar-profile-name'>@{profile['username']}</div>"
                f"<div class='sidebar-profile-handle'>{profile['name']} · "
                f"{profile['stats']['followers']:,} followers</div>"
                "</div></div>",
                unsafe_allow_html=True,
            )

        # ── URL input ──────────────────────────────────────────────────────
        st.markdown(
            "<div style='padding: 0 4px;'>",
            unsafe_allow_html=True,
        )
        st.markdown(
            "<div style='font-size:0.75rem;font-weight:600;color:#6B7280;"
            "text-transform:uppercase;letter-spacing:0.06em;margin-bottom:6px;'>"
            "Analyse a Profile</div>",
            unsafe_allow_html=True,
        )
        url_input = st.text_input(
            "Profile URL",
            placeholder="instagram.com/nike",
            key="sm_url_input",
            label_visibility="collapsed",
        )
        analyze_clicked = st.button(
            "Analyse Profile", type="primary", use_container_width=True
        )
        st.markdown("</div>", unsafe_allow_html=True)

        if analyze_clicked and url_input.strip():
            _load_from_url(url_input.strip())

        # ── Load sample if nothing loaded ──────────────────────────────────
        if "df_clean" not in st.session_state:
            _load_sample()

        if err := st.session_state.get("_clean_error"):
            st.error(f"⚠ {err}")
            return None

        df = st.session_state.get("df_clean")
        if df is not None and not profile:
            st.markdown(
                "<div style='padding:0 4px;'>"
                "<div style='font-size:0.78rem;color:#10B981;font-weight:600;"
                "margin-top:8px;'>✓ Sample dataset loaded</div>"
                "<div style='font-size:0.75rem;color:#6B7280;'>"
                f"{len(df):,} posts ready</div></div>",
                unsafe_allow_html=True,
            )

        # ── Today's Brief (compact) ────────────────────────────────────────
        if df is not None:
            st.markdown(
                "<div style='margin-top:12px;border-top:1px solid #E5E7EB;"
                "padding-top:12px;padding-left:4px;padding-right:4px;'>",
                unsafe_allow_html=True,
            )
            from src.recommend import get_now_recommendation
            now_rec = get_now_recommendation(df)
            today = date.today().strftime("%a, %d %b %Y")
            st.markdown(
                "<div style='font-size:0.72rem;font-weight:700;text-transform:uppercase;"
                "letter-spacing:0.06em;color:#6B7280;margin-bottom:8px;'>Today's Brief</div>"
                f"<div style='font-size:0.8rem;color:#1F2937;margin-bottom:4px;'>"
                f"<b>{today}</b></div>"
                f"<div style='font-size:0.8rem;color:#6B7280;margin-bottom:2px;'>"
                f"Best type: <b style='color:#1F2937'>{now_rec['best_content_type']}</b></div>"
                f"<div style='font-size:0.8rem;color:#6B7280;'>"
                f"Best hour: <b style='color:#1F2937'>{now_rec['best_upcoming_hour']:02d}:00</b></div>",
                unsafe_allow_html=True,
            )
            st.markdown("</div>", unsafe_allow_html=True)

    return st.session_state.get("df_clean")


def _load_from_url(url: str) -> None:
    from src.social_parser import parse_url, generate_posts, profile_stats
    from src.cleaning import clean
    from src.features import add_engagement_features

    parsed = parse_url(url)
    if parsed is None:
        st.session_state["_clean_error"] = (
            "Could not recognise that URL. "
            "Try instagram.com/username, tiktok.com/@username, "
            "youtube.com/@channel, or twitter.com/username."
        )
        return

    platform = parsed["platform"]
    username = parsed["username"]

    try:
        raw   = generate_posts(platform, username, n=400)
        stats = profile_stats(platform, username)

        st.session_state["_raw_row_count"] = len(raw)
        df = clean(raw)
        df = add_engagement_features(df)
        st.session_state["df_clean"]         = df
        st.session_state["df_raw"]           = raw
        st.session_state["_clean_row_count"] = len(df)
        st.session_state["_data_source"]     = f"{parsed['icon']} @{username} on {parsed['name']}"
        st.session_state["_clean_error"]     = None
        st.session_state["_profile_info"]    = {
            "platform": platform,
            "username": username,
            "name":     parsed["name"],
            "icon":     parsed["icon"],
            "color":    parsed["color"],
            "stats":    stats,
        }
        for k in ("_model_result",):
            st.session_state.pop(k, None)
    except Exception as exc:
        st.session_state["_clean_error"] = str(exc)


def _load_sample() -> None:
    from src.cleaning import clean
    from src.data import load_sample
    from src.features import add_engagement_features
    try:
        df = load_sample()
        st.session_state["_raw_row_count"]  = len(df)
        df = clean(df)
        df = add_engagement_features(df)
        st.session_state["df_clean"]         = df
        st.session_state["df_raw"]           = df
        st.session_state["_clean_row_count"] = len(df)
        st.session_state["_data_source"]     = "Synthetic sample (2,000 posts)"
        st.session_state["_clean_error"]     = None
        st.session_state.pop("_profile_info", None)
    except Exception as exc:
        st.session_state["_clean_error"] = str(exc)
