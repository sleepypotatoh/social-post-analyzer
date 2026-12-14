"""
generate_sample_data.py
Creates sample_posts.csv: 60 SIMULATED social media posts over 8 weeks.
This is made-up practice data, not a real account. Swap in a real export later.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)          # fixed seed = same data every time

N = 60
# Pick 60 random days across 8 weeks, then sort them in order
dates = pd.Series(pd.to_datetime(rng.choice(pd.date_range("2026-10-05", "2026-11-29"), N)))
dates = dates.sort_values().reset_index(drop=True)

formats = rng.choice(["Reel", "Carousel", "Static image", "Story"], N, p=[0.3, 0.3, 0.25, 0.15])
hours = rng.choice(range(7, 24), N)

# Reach depends on format (reels travel furthest)
base_reach = {"Reel": 5200, "Carousel": 3000, "Static image": 2200, "Story": 1500}
# Engagement rate depends on format (carousels people interact with most)
base_er = {"Reel": 0.060, "Carousel": 0.105, "Static image": 0.055, "Story": 0.070}

rows = []
for d, f, h in zip(dates, formats, hours):
    reach = int(rng.normal(base_reach[f], base_reach[f] * 0.2))
    er = base_er[f]
    if d.dayofweek >= 5:                  # weekends do a bit better
        er *= 1.15
    if 18 <= h <= 21:                     # evenings do better
        er *= 1.20
    er *= rng.normal(1, 0.12)
    total = int(reach * er)
    likes = int(total * 0.72)
    comments = int(total * 0.10)
    shares = int(total * 0.08)
    saves = total - likes - comments - shares
    rows.append([d.date(), h, f, reach, likes, comments, shares, saves])

df = pd.DataFrame(rows, columns=["date", "hour", "format", "reach", "likes", "comments", "shares", "saves"])
df.to_csv("sample_posts.csv", index=False)
print(f"Saved {len(df)} posts to sample_posts.csv")
