"""
visualizations.py
-----------------
All chart generation for the RFM analysis project.
Saves plots as PNG files into the /visuals directory.
"""

import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns

VISUALS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "visuals")
os.makedirs(VISUALS_DIR, exist_ok=True)

# Consistent color palette per segment
SEGMENT_COLORS = {
    "Champions":          "#2ECC71",
    "Loyal Customers":    "#F1C40F",
    "Potential Loyalists":"#3498DB",
    "New Customers":      "#1ABC9C",
    "Promising":          "#9B59B6",
    "At Risk":            "#E67E22",
    "About to Sleep":     "#E74C3C",
    "Can't Lose Them":    "#C0392B",
    "Hibernating":        "#95A5A6",
    "Lost":               "#7F8C8D",
}

sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams.update({
    "figure.dpi":      150,
    "font.family":     "DejaVu Sans",
    "axes.titlesize":  14,
    "axes.labelsize":  11,
})


def _save(fig, filename):
    path = os.path.join(VISUALS_DIR, filename)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"   💾 Saved: {path}")
    return path


# ─────────────────────────────────────────────────────────────────
# 1. RFM Distributions
# ─────────────────────────────────────────────────────────────────

def plot_rfm_distributions(rfm):
    """Histogram of Recency, Frequency, Monetary distributions."""
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    fig.suptitle("RFM Metric Distributions", fontsize=16, fontweight="bold", y=1.02)

    metrics = [
        ("Recency",   "Days Since Last Purchase", "#E74C3C"),
        ("Frequency", "Number of Orders",         "#3498DB"),
        ("Monetary",  "Total Spend (£)",           "#2ECC71"),
    ]

    for ax, (col, xlabel, color) in zip(axes, metrics):
        data = rfm[col]
        # Cap at 99th percentile for readability
        cap = data.quantile(0.99)
        ax.hist(data[data <= cap], bins=40, color=color, edgecolor="white", alpha=0.85)
        ax.set_title(col, fontweight="bold")
        ax.set_xlabel(xlabel)
        ax.set_ylabel("Number of Customers")
        ax.axvline(data.median(), color="black", linestyle="--", linewidth=1.2, label=f"Median: {data.median():.0f}")
        ax.legend(fontsize=9)

    plt.tight_layout()
    return _save(fig, "1_rfm_distributions.png")


# ─────────────────────────────────────────────────────────────────
# 2. Score Distributions
# ─────────────────────────────────────────────────────────────────

def plot_score_distributions(rfm):
    """Bar charts of R, F, M score counts."""
    fig, axes = plt.subplots(1, 3, figsize=(14, 5))
    fig.suptitle("RFM Score Distributions (1 = Worst, 4 = Best)", fontsize=15, fontweight="bold")

    score_cols = [("R_Score", "Recency Score",   "#E74C3C"),
                  ("F_Score", "Frequency Score",  "#3498DB"),
                  ("M_Score", "Monetary Score",   "#2ECC71")]

    for ax, (col, title, color) in zip(axes, score_cols):
        counts = rfm[col].value_counts().sort_index()
        bars = ax.bar(counts.index, counts.values, color=color, edgecolor="white", alpha=0.85)
        ax.set_title(title, fontweight="bold")
        ax.set_xlabel("Score")
        ax.set_ylabel("Customer Count")
        ax.set_xticks([1, 2, 3, 4])
        for bar in bars:
            ax.text(bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + 10,
                    f"{int(bar.get_height()):,}",
                    ha="center", va="bottom", fontsize=9)

    plt.tight_layout()
    return _save(fig, "2_score_distributions.png")


# ─────────────────────────────────────────────────────────────────
# 3. Segment Pie Chart
# ─────────────────────────────────────────────────────────────────

def plot_segment_pie(rfm):
    """Pie chart showing customer count per segment."""
    counts = rfm["Segment"].value_counts()
    colors = [SEGMENT_COLORS.get(s, "#BDC3C7") for s in counts.index]

    fig, ax = plt.subplots(figsize=(10, 8))
    wedges, texts, autotexts = ax.pie(
        counts.values,
        labels=counts.index,
        colors=colors,
        autopct="%1.1f%%",
        startangle=140,
        pctdistance=0.82,
        wedgeprops=dict(edgecolor="white", linewidth=1.5),
    )
    for text in texts:
        text.set_fontsize(10)
    for autotext in autotexts:
        autotext.set_fontsize(8)
        autotext.set_fontweight("bold")

    ax.set_title("Customer Segment Distribution", fontsize=16, fontweight="bold", pad=20)
    plt.tight_layout()
    return _save(fig, "3_segment_distribution.png")


# ─────────────────────────────────────────────────────────────────
# 4. Revenue by Segment (Horizontal Bar)
# ─────────────────────────────────────────────────────────────────

def plot_revenue_by_segment(rfm):
    """Horizontal bar chart of total revenue per segment."""
    rev = rfm.groupby("Segment")["Monetary"].sum().sort_values(ascending=True)
    colors = [SEGMENT_COLORS.get(s, "#BDC3C7") for s in rev.index]

    fig, ax = plt.subplots(figsize=(10, 7))
    bars = ax.barh(rev.index, rev.values, color=colors, edgecolor="white")

    for bar in bars:
        ax.text(bar.get_width() + rev.max() * 0.01,
                bar.get_y() + bar.get_height() / 2,
                f"£{bar.get_width():,.0f}",
                va="center", fontsize=9)

    ax.set_xlabel("Total Revenue (£)")
    ax.set_title("Total Revenue by Customer Segment", fontsize=15, fontweight="bold")
    ax.set_xlim(0, rev.max() * 1.2)
    plt.tight_layout()
    return _save(fig, "4_revenue_by_segment.png")


# ─────────────────────────────────────────────────────────────────
# 5. Recency vs Frequency Scatter
# ─────────────────────────────────────────────────────────────────

def plot_recency_vs_frequency(rfm):
    """Scatter plot coloured by segment, capped at 99th percentile."""
    r_cap = rfm["Recency"].quantile(0.99)
    f_cap = rfm["Frequency"].quantile(0.99)
    plot_df = rfm[(rfm["Recency"] <= r_cap) & (rfm["Frequency"] <= f_cap)].copy()

    fig, ax = plt.subplots(figsize=(12, 8))

    for seg, grp in plot_df.groupby("Segment"):
        color = SEGMENT_COLORS.get(seg, "#BDC3C7")
        ax.scatter(grp["Recency"], grp["Frequency"],
                   label=seg, color=color, alpha=0.65, s=25, edgecolors="none")

    ax.set_xlabel("Recency (days since last purchase)", fontsize=11)
    ax.set_ylabel("Frequency (number of orders)", fontsize=11)
    ax.set_title("Recency vs Frequency by Segment", fontsize=15, fontweight="bold")
    ax.legend(bbox_to_anchor=(1.01, 1), loc="upper left", fontsize=9, frameon=True)
    plt.tight_layout()
    return _save(fig, "5_recency_vs_frequency.png")


# ─────────────────────────────────────────────────────────────────
# 6. RFM Heatmap (Avg Scores per Segment)
# ─────────────────────────────────────────────────────────────────

def plot_rfm_heatmap(rfm):
    """Heatmap of average R/F/M scores per segment."""
    heat = rfm.groupby("Segment")[["R_Score", "F_Score", "M_Score"]].mean().round(2)
    heat = heat.sort_values("R_Score", ascending=False)

    fig, ax = plt.subplots(figsize=(8, 7))
    sns.heatmap(heat, annot=True, fmt=".2f", cmap="RdYlGn",
                linewidths=0.5, linecolor="white",
                vmin=1, vmax=4, ax=ax,
                annot_kws={"size": 11, "weight": "bold"})
    ax.set_title("Average RFM Scores by Segment\n(1 = Worst → 4 = Best)",
                 fontsize=14, fontweight="bold")
    ax.set_xlabel("")
    ax.set_ylabel("")
    plt.xticks(rotation=0)
    plt.yticks(rotation=0)
    plt.tight_layout()
    return _save(fig, "6_rfm_heatmap.png")


# ─────────────────────────────────────────────────────────────────
# 7. Monetary Box Plot by Segment
# ─────────────────────────────────────────────────────────────────

def plot_monetary_boxplot(rfm):
    """Box plot of spend distribution per segment (capped at 99th pct)."""
    cap = rfm["Monetary"].quantile(0.99)
    plot_df = rfm[rfm["Monetary"] <= cap].copy()

    order = plot_df.groupby("Segment")["Monetary"].median().sort_values(ascending=False).index
    palette = {s: SEGMENT_COLORS.get(s, "#BDC3C7") for s in order}

    fig, ax = plt.subplots(figsize=(13, 6))
    sns.boxplot(data=plot_df, x="Segment", y="Monetary",
                order=order, palette=palette, ax=ax,
                flierprops=dict(marker="o", markersize=3, alpha=0.4))
    ax.set_xticklabels(ax.get_xticklabels(), rotation=30, ha="right")
    ax.set_xlabel("")
    ax.set_ylabel("Customer Spend (£)")
    ax.set_title("Spend Distribution by Segment", fontsize=15, fontweight="bold")
    plt.tight_layout()
    return _save(fig, "7_monetary_boxplot.png")


# ─────────────────────────────────────────────────────────────────
# Master function
# ─────────────────────────────────────────────────────────────────

def generate_all_visuals(rfm):
    """Generate all visualizations and return list of saved paths."""
    print("\n🎨 Generating visualizations...")
    paths = []
    paths.append(plot_rfm_distributions(rfm))
    paths.append(plot_score_distributions(rfm))
    paths.append(plot_segment_pie(rfm))
    paths.append(plot_revenue_by_segment(rfm))
    paths.append(plot_recency_vs_frequency(rfm))
    paths.append(plot_rfm_heatmap(rfm))
    paths.append(plot_monetary_boxplot(rfm))
    print(f"\n✅ All {len(paths)} visuals saved to: {VISUALS_DIR}")
    return paths
