"""
Parse social media profile URLs and generate realistic mock post data
for the entered handle. Uses the username as a reproducible seed so
the same URL always produces the same dataset.
"""
import hashlib
import re
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

# ── Platform registry ─────────────────────────────────────────────────────────
PLATFORMS = {
    "instagram": {
        "name": "Instagram", "icon": "📸", "color": "#E1306C",
        "content_types": ["Reel", "Image", "Carousel"],
        "ct_probs":       [0.45,   0.35,    0.20],
        "follower_range": (2_000,  800_000),
        "views_base":     (7.0,    1.2),
    },
    "tiktok": {
        "name": "TikTok",    "icon": "🎵", "color": "#010101",
        "content_types": ["Video", "Reel"],
        "ct_probs":       [0.65,   0.35],
        "follower_range": (5_000,  2_000_000),
        "views_base":     (8.0,    1.4),
    },
    "youtube": {
        "name": "YouTube",   "icon": "▶️", "color": "#FF0000",
        "content_types": ["Video", "Reel"],
        "ct_probs":       [0.75,   0.25],
        "follower_range": (1_000,  500_000),
        "views_base":     (7.8,    1.3),
    },
    "twitter": {
        "name": "Twitter/X", "icon": "🐦", "color": "#1DA1F2",
        "content_types": ["Image", "Video", "Carousel"],
        "ct_probs":       [0.60,   0.25,    0.15],
        "follower_range": (500,    300_000),
        "views_base":     (6.5,    1.1),
    },
    "x.com": {
        "name": "Twitter/X", "icon": "🐦", "color": "#1DA1F2",
        "content_types": ["Image", "Video", "Carousel"],
        "ct_probs":       [0.60,   0.25,    0.15],
        "follower_range": (500,    300_000),
        "views_base":     (6.5,    1.1),
    },
}


def parse_url(url: str):
    """Return {platform, username, name, icon, color, ...} or None."""
    url = url.strip()
    lower = url.lower()
    for key, info in PLATFORMS.items():
        if key in lower:
            patterns = [
                rf'(?:www\.)?{re.escape(key)}\.com/@?([A-Za-z0-9_.]+)',
                rf'(?:www\.)?{re.escape(key)}\.com/channel/([A-Za-z0-9_.]+)',
                rf'(?:www\.)?{re.escape(key)}\.com/c/([A-Za-z0-9_.]+)',
            ]
            username = "demo_account"
            for pat in patterns:
                m = re.search(pat, url, re.IGNORECASE)
                if m:
                    username = m.group(1)
                    break
            return {"platform": key, "username": username, **info}
    return None


def _seed(platform: str, username: str) -> int:
    h = hashlib.md5(f"{platform}:{username}".lower().encode()).hexdigest()
    return int(h[:8], 16)


def profile_stats(platform: str, username: str) -> dict:
    """Reproducible mock profile-level statistics."""
    rng = np.random.RandomState(_seed(platform, username))
    info = PLATFORMS[platform]
    lo, hi = info["follower_range"]
    followers  = int(rng.randint(lo, hi))
    following  = int(rng.randint(100, min(5_000, followers // 4 + 1)))
    posts_n    = int(rng.randint(60, 600))
    avg_eng    = float(round(rng.uniform(0.015, 0.12), 4))
    growth_pct = float(round(rng.uniform(-2.0, 18.0), 1))
    return {
        "followers":    followers,
        "following":    following,
        "posts_count":  posts_n,
        "avg_engagement": avg_eng,
        "monthly_growth_pct": growth_pct,
    }


def generate_posts(platform: str, username: str, n: int = 400) -> pd.DataFrame:
    """Generate a mock post-level DataFrame compatible with the cleaning pipeline."""
    seed = _seed(platform, username)
    rng  = np.random.RandomState(seed)
    info = PLATFORMS[platform]

    # Dates: last 2 years up to today
    end   = datetime.today()
    start = end - timedelta(days=730)
    total_days = (end - start).days
    day_offsets = np.sort(rng.randint(0, total_days, n))
    dates = [start + timedelta(days=int(d)) for d in day_offsets]

    content_types = rng.choice(info["content_types"], n, p=info["ct_probs"])

    # Posting hour — bimodal (morning + evening)
    hour_probs = np.array([
        0.004, 0.002, 0.002, 0.002, 0.007, 0.012,
        0.030, 0.052, 0.070, 0.065, 0.045, 0.042,
        0.058, 0.052, 0.038, 0.032, 0.032, 0.042,
        0.068, 0.090, 0.080, 0.062, 0.042, 0.018,
    ])
    hour_probs /= hour_probs.sum()
    posting_hours = rng.choice(range(24), n, p=hour_probs)

    # Caption / hashtag by content type
    ct_cap = {"Reel": (20, 250), "Image": (60, 600),
               "Carousel": (120, 900), "Video": (40, 350)}
    ct_hash = {"Reel": (8, 30), "Image": (4, 22),
                "Carousel": (5, 20), "Video": (5, 22)}
    default_range = (30, 300)
    caption_lengths = np.array([
        rng.randint(*ct_cap.get(ct, default_range)) for ct in content_types
    ])
    hashtags_counts = np.array([
        rng.randint(*ct_hash.get(ct, (5, 20))) for ct in content_types
    ])

    # Base views from platform-specific lognormal
    mean_v, sigma_v = info["views_base"]
    base_views = rng.lognormal(mean=mean_v, sigma=sigma_v, size=n)

    ct_mult = {"Reel": 3.0, "Video": 2.4, "Carousel": 1.6, "Image": 1.0,
               "Short": 2.8, "Thread": 0.8, "Post": 1.0}
    ct_factor = np.array([ct_mult.get(ct, 1.0) for ct in content_types])

    peak = {8: 1.4, 9: 1.7, 10: 1.6, 19: 1.6, 20: 1.8, 21: 1.5}
    hour_factor = np.array([peak.get(int(h), 1.0) for h in posting_hours])

    dow_names = [d.strftime("%A") for d in dates]
    dow_mult  = {"Saturday": 1.35, "Sunday": 1.25, "Friday": 1.15}
    dow_factor = np.array([dow_mult.get(d, 1.0) for d in dow_names])

    cap_bonus  = np.where((caption_lengths >= 150) & (caption_lengths <= 400), 1.15, 1.0)
    hash_bonus = np.where((hashtags_counts >= 8)   & (hashtags_counts <= 20),  1.12, 1.0)
    noise      = rng.lognormal(0.0, 0.25, n)

    views = np.clip(
        (base_views * ct_factor * hour_factor * dow_factor
         * cap_bonus * hash_bonus * noise).astype(int), 10, None
    )
    viral_idx  = rng.choice(n, max(2, int(n * 0.015)), replace=False)
    viral_mult = rng.randint(8, 40, len(viral_idx))
    views[viral_idx] *= viral_mult

    likes    = np.clip((views * rng.uniform(0.06, 0.22, n)).astype(int), 1, None)
    comments = np.clip((views * rng.uniform(0.005, 0.045, n)).astype(int), 0, None)
    shares   = np.clip((views * rng.uniform(0.004, 0.025, n)).astype(int), 0, None)
    saves    = np.clip((views * rng.uniform(0.012, 0.055, n)).astype(int), 0, None)

    return pd.DataFrame({
        "date":           [d.strftime("%Y-%m-%d") for d in dates],
        "content_type":   content_types,
        "posting_hour":   posting_hours.astype(int),
        "caption_length": caption_lengths.astype(int),
        "hashtags_count": hashtags_counts.astype(int),
        "views":          views.astype(int),
        "likes":          likes.astype(int),
        "comments":       comments.astype(int),
        "shares":         shares.astype(int),
        "saves":          saves.astype(int),
    })
