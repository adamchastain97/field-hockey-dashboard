import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import rankdata

st.set_page_config(layout="wide")
plt.style.use("dark_background")

# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------
def load_data(uploaded_file):
    df = pd.read_excel(uploaded_file, engine="openpyxl")
    df = df.iloc[:-1]  # drop summary row if present
    return df

# --------------------------------------------------
# SPEED ZONE DISTRIBUTION
# --------------------------------------------------
def plot_speed_zone_distribution(df):
    speed_cols = [
        "Distance (speed | low) (mi)",
        "Distance (speed | medium) (mi)",
        "Distance (speed | high) (mi)",
        "Distance (speed | very high) (mi)",
        "Distance (speed | extreme) (mi)"
    ]

    df_pct = df[speed_cols].div(df[speed_cols].sum(axis=1), axis=0) * 100
    colors = ["#00b050", "#ffff00", "#ffc000", "#ff0000", "#7030a0"]

    fig, ax = plt.subplots(figsize=(12,6))
    bottom = np.zeros(len(df))

    for col, c in zip(speed_cols, colors):
        ax.bar(df["Player"], df_pct[col], bottom=bottom, color=c)
        bottom += df_pct[col].values

    ax.set_ylabel("% of Total Distance")
    ax.set_title("Distribution of Speed Zones (% Build Within Zones)")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    st.pyplot(fig)

# --------------------------------------------------
# RUNS OVER 90%
# --------------------------------------------------
def plot_over_90(df):
    df["Over90"] = df["Speed (% of max.) (%)"] >= 90
    df["Over90_Count"] = df["Over90"].astype(int)

    fig, ax = plt.subplots(figsize=(10,5))
    ax.bar(df["Player"], df["Over90_Count"], color="red")

    ax.set_ylabel("Count")
    ax.set_title("Runs Over 90% Max Speed")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    st.pyplot(fig)

# --------------------------------------------------
# ACCELERATION / DECELERATION
# --------------------------------------------------
def plot_accel_decel(df):
    x = np.arange(len(df))
    w = 0.35

    fig, ax = plt.subplots(figsize=(12,6))
    ax.bar(x - w/2, df["Accelerations"], width=w, label="Accelerations", color="orange")
    ax.bar(x + w/2, df["Decelerations"], width=w, label="Decelerations", color="purple")

    ax.set_xticks(x)
    ax.set_xticklabels(df["Player"], rotation=45, ha="right")
    ax.set_ylabel("Count")
    ax.set_title("Acceleration vs Deceleration Load")
    ax.legend()

    plt.tight_layout()
    st.pyplot(fig)

# --------------------------------------------------
# TOTAL DISTANCE (SORTED + COLORED)
# --------------------------------------------------
def plot_total_distance(df):
    df_sorted = df.sort_values("Distance (mi)").reset_index(drop=True)
    dist = df_sorted["Distance (mi)"]

    p25 = np.percentile(dist, 25)
    p75 = np.percentile(dist, 75)

    colors = []
    for d in dist:
        if d < p25:
            colors.append("green")
        elif d < p75:
            colors.append("orange")
        else:
            colors.append("red")

    fig, ax = plt.subplots(figsize=(14,5))
    ax.bar(df_sorted["Player"], dist, color=colors)

    ax.axhline(2, color="yellow", linestyle="--", linewidth=1)
    ax.axhline(3, color="yellow", linestyle="--", linewidth=1)

    ax.set_ylabel("Distance (mi)")
    ax.set_title("Total Distance (Sorted Low → High, 2–3 Mile Target)")
    plt.xticks(rotation=45, ha="right")

    plt.tight_layout()
    st.pyplot(fig)

# --------------------------------------------------
# TOTAL DISTANCE PERCENTILE (EVENLY SPACED)
# --------------------------------------------------
def plot_distance_percentile(df):
    dist = df["Distance (mi)"]
    df["Distance Percentile"] = rankdata(dist, method="average") / len(dist) * 100

    dfp = df.sort_values("Distance Percentile").reset_index(drop=True)

    colors = []
    for p in dfp["Distance Percentile"]:
        if p < 25:
            colors.append("green")
        elif p < 75:
            colors.append("orange")
        else:
            colors.append("red")

    fig, ax = plt.subplots(figsize=(14,6))
    ax.bar(dfp["Player"], dfp["Distance Percentile"], color=colors)

    ax.axhline(25, linestyle="--", color="green", label="25th percentile")
    ax.axhline(50, linestyle="--", color="yellow", label="50th percentile")
    ax.axhline(75, linestyle="--", color="red", label="75th percentile")

    ax.set_ylim(0, 100)
    ax.set_ylabel("Percentile Rank (%)")
    ax.set_title("Total Distance Percentile (Normalized)")
    ax.legend()

    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    st.pyplot(fig)

# --------------------------------------------------
# STREAMLIT UI
# --------------------------------------------------
st.title("Field Hockey Performance Load Dashboard")

uploaded_file = st.file_uploader("Upload Excel File", type=["xlsx"])

if uploaded_file:
    df = load_data(uploaded_file)
    st.success("File uploaded successfully")

    plot_total_distance(df)
    plot_distance_percentile(df)
    plot_speed_zone_distribution(df)
    plot_over_90(df)
    plot_accel_decel(df)