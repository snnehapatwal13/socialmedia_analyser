"""
Generate a synthetic post-level dataset of ~2,000 rows with fixed seed 42.
Run once: python data/generate_sample.py
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import os

SEED = 42
N = 2000
OUTPUT = os.path.join(os.path.dirname(__file__), "sample.csv")

np.random.seed(SEED)

# Date range: 2023-01-01 to 2025-11-30
start = datetime(2023, 1, 1)
end = datetime(2025, 11, 30)
total_days = (end - start).days
day_offsets = np.sort(np.random.randint(0, total_days, N))
dates = [start + timedelta(days=int(d)) for d in day_offsets]

# Content type (Reel 42%, Image 33%, Carousel 15%, Video 10%)
content_types = np.random.choice(
    ["Reel", "Image", "Carousel", "Video"],
    N,
    p=[0.42, 0.33, 0.15, 0.10],
)

# Posting hour — bimodal (morning + evening peaks)
hour_probs = np.array([
    0.004, 0.002, 0.002, 0.002, 0.007, 0.012,   # 0–5
    0.030, 0.052, 0.070, 0.065, 0.045, 0.042,   # 6–11
    0.058, 0.052, 0.038, 0.032, 0.032, 0.042,   # 12–17
    0.068, 0.090, 0.080, 0.062, 0.042, 0.018,   # 18–23
])
hour_probs /= hour_probs.sum()
posting_hours = np.random.choice(range(24), N, p=hour_probs)

# Realistic caption length per content type
ct_caption_ranges = {
    "Reel":     (20,  250),
    "Image":    (60,  600),
    "Carousel": (120, 900),
    "Video":    (40,  350),
}
caption_lengths = np.array([
    np.random.randint(*ct_caption_ranges[ct]) for ct in content_types
])

# Realistic hashtag count per content type
ct_hashtag_ranges = {
    "Reel":     (8,  30),
    "Image":    (4,  22),
    "Carousel": (5,  20),
    "Video":    (5,  22),
}
hashtags_counts = np.array([
    np.random.randint(*ct_hashtag_ranges[ct]) for ct in content_types
])

# Base views: log-normal
base_views = np.random.lognormal(mean=7.6, sigma=1.1, size=N)

# Content-type multiplier (stronger signal for ML)
ct_mult = {"Reel": 3.0, "Video": 2.2, "Carousel": 1.6, "Image": 1.0}
ct_factor = np.array([ct_mult[c] for c in content_types])

# Hour multiplier (stronger peak-hour signal)
peak_hours = {
    8: 1.4, 9: 1.7, 10: 1.6, 11: 1.3,
    12: 1.4, 13: 1.3,
    19: 1.6, 20: 1.8, 21: 1.5, 22: 1.2,
}
hour_factor = np.array([peak_hours.get(int(h), 1.0) for h in posting_hours])

# Weekday multiplier (stronger weekend signal)
dow_names = [d.strftime("%A") for d in dates]
dow_mult = {"Saturday": 1.35, "Sunday": 1.25, "Friday": 1.15, "Thursday": 1.05}
dow_factor = np.array([dow_mult.get(d, 1.0) for d in dow_names])

# Caption length bonus: sweet-spot 150-400 chars boosts views
caption_bonus = np.where(
    (caption_lengths >= 150) & (caption_lengths <= 400), 1.15, 1.0
)

# Hashtag bonus: 8-20 hashtags is the sweet spot
hashtag_bonus = np.where(
    (hashtags_counts >= 8) & (hashtags_counts <= 20), 1.12, 1.0
)

# Reduced noise for stronger feature signal
noise = np.random.lognormal(mean=0.0, sigma=0.25, size=N)

views = np.clip(
    (base_views * ct_factor * hour_factor * dow_factor
     * caption_bonus * hashtag_bonus * noise).astype(int),
    10, None,
)

# Add ~1.5% viral posts
viral_idx = np.random.choice(N, max(2, int(N * 0.015)), replace=False)
viral_mult = np.random.randint(8, 40, len(viral_idx))
views[viral_idx] = views[viral_idx] * viral_mult

# Engagement metrics (correlated with views)
likes    = np.clip((views * np.random.uniform(0.06, 0.22, N)).astype(int), 1, None)
comments = np.clip((views * np.random.uniform(0.005, 0.045, N)).astype(int), 0, None)
shares   = np.clip((views * np.random.uniform(0.004, 0.025, N)).astype(int), 0, None)
saves    = np.clip((views * np.random.uniform(0.012, 0.055, N)).astype(int), 0, None)

df = pd.DataFrame({
    "date":            [d.strftime("%Y-%m-%d") for d in dates],
    "content_type":    content_types,
    "posting_hour":    posting_hours.astype(int),
    "caption_length":  caption_lengths.astype(int),
    "hashtags_count":  hashtags_counts.astype(int),
    "views":           views.astype(int),
    "likes":           likes.astype(int),
    "comments":        comments.astype(int),
    "shares":          shares.astype(int),
    "saves":           saves.astype(int),
})

df.to_csv(OUTPUT, index=False)
print(f"Generated {len(df)} rows → {OUTPUT}")
