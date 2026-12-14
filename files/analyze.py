"""
analyze.py: Social Post Analyzer
Reads a CSV of social media posts and finds what actually works:
which format, which day and which time of day get the most engagement.

Run:  python analyze.py                 (uses sample_posts.csv)
      python analyze.py my_posts.csv    (uses your own file)
"""
import sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")                    # lets us save charts without a screen
import matplotlib.pyplot as plt

# ---------- 1. LOAD ----------
path = sys.argv[1] if len(sys.argv) > 1 else "sample_posts.csv"
df = pd.read_csv(path, parse_dates=["date"])

# ---------- 2. CALCULATE ----------
# Engagement = every way someone interacted. Rate = engagement as a % of people reached.
df["engagement"] = df["likes"] + df["comments"] + df["shares"] + df["saves"]
df["engagement_rate"] = df["engagement"] / df["reach"] * 100

df["day"] = df["date"].dt.day_name()

def time_of_day(hour):
    if 5 <= hour <= 11:
        return "Morning"
    if 12 <= hour <= 16:
        return "Afternoon"
    if 17 <= hour <= 21:
        return "Evening"
    return "Night"

df["time_of_day"] = df["hour"].apply(time_of_day)

# ---------- 3. GROUP & COMPARE ----------
by_format = df.groupby("format")["engagement_rate"].mean().sort_values(ascending=False)
reach_by_format = df.groupby("format")["reach"].mean()

day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
by_day = df.groupby("day")["engagement_rate"].mean().reindex(day_order)

time_order = ["Morning", "Afternoon", "Evening", "Night"]
by_time = df.groupby("time_of_day")["engagement_rate"].mean().reindex(time_order)

# ---------- 4. INSIGHTS ----------
best_format = by_format.idxmax()
worst_format = by_format.idxmin()
best_day = by_day.idxmax()
best_time = by_time.idxmax()
top_reach_format = reach_by_format.idxmax()
lift = by_format.max() / by_format.min()

print(f"Analysed {len(df)} posts from {df['date'].min().date()} to {df['date'].max().date()}\n")
print("Average engagement rate by format:")
for name, rate in by_format.items():
    print(f"  {name:<14}{rate:.1f}%")

top5 = df.nlargest(5, "engagement_rate")[["date", "format", "reach", "engagement_rate"]].copy()
top5["date"] = top5["date"].dt.date
top5["engagement_rate"] = top5["engagement_rate"].round(1)
print("\nTOP 5 POSTS")
print(top5.to_string(index=False))
print()
print("WHAT I'D DO NEXT")
print(f"1. Make more {best_format} posts: they get {lift:.1f}x the engagement rate of {worst_format} posts.")
print(f"2. Post on {best_day}s, in the {best_time.lower()}, when people engage most.")
print(f"3. Use {top_reach_format}s to reach new people, and {best_format}s to turn them into fans.")

# ---------- 5. CHART ----------
colors = ["#EFE8DD", "#76ABAE", "#303841", "#FF5722"]
fig, axes = plt.subplots(1, 3, figsize=(15, 4.6))
fig.suptitle("Social Post Analyzer: what drives engagement (simulated data)", fontsize=14, fontweight="bold")

by_format.plot(kind="bar", ax=axes[0], color=colors, edgecolor="black")
axes[0].set_title("By format")
by_day.plot(kind="bar", ax=axes[1], color="#76ABAE", edgecolor="black")
axes[1].set_title("By day of week")
by_time.plot(kind="bar", ax=axes[2], color="#FF5722", edgecolor="black")
axes[2].set_title("By time of day")

for ax in axes:
    ax.set_ylabel("Avg engagement rate (%)")
    ax.set_xlabel("")
    ax.tick_params(axis="x", rotation=35)
    ax.spines[["top", "right"]].set_visible(False)

plt.tight_layout()
plt.savefig("results.png", dpi=150)
print("\nChart saved to results.png")
