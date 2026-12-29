import nbformat as nbf

nb = nbf.v4.new_notebook()

cells = []

# ── Title ──────────────────────────────────────────────────────────────
cells.append(nbf.v4.new_markdown_cell("""# 🛒 Customer Segmentation Using RFM Analysis
## End-to-End Data Science Project

**Dataset:** UCI Online Retail Dataset  
**Goal:** Segment customers by purchasing behaviour to enable targeted marketing  

---

### What is RFM?

| Metric | Meaning | Direction |
|--------|---------|-----------|
| **R**ecency | Days since last purchase | Lower → Better |
| **F**requency | Number of unique orders | Higher → Better |
| **M**onetary | Total money spent | Higher → Better |

---
"""))

# ── Setup ──────────────────────────────────────────────────────────────
cells.append(nbf.v4.new_markdown_cell("## 1. Setup & Imports"))
cells.append(nbf.v4.new_code_cell("""import os, sys
sys.path.insert(0, os.path.abspath("../src"))

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from data_loader    import download_dataset, load_data, preprocess_data
from rfm_analysis   import compute_rfm, assign_rfm_scores, get_rfm_quantile_summary
from segmentation   import label_segments, generate_segment_report, MARKETING_STRATEGIES
from visualizations import generate_all_visuals

pd.set_option("display.float_format", "{:.2f}".format)
pd.set_option("display.max_columns", 20)
print("✅ Imports successful")
"""))

# ── Load ──────────────────────────────────────────────────────────────
cells.append(nbf.v4.new_markdown_cell("## 2. Load & Explore Raw Data"))
cells.append(nbf.v4.new_code_cell("""download_dataset()
raw_df = load_data()
raw_df.head(10)
"""))
cells.append(nbf.v4.new_code_cell("""print(f"Shape: {raw_df.shape}")
print(f"\\nColumn dtypes:")
print(raw_df.dtypes)
print(f"\\nMissing values:")
print(raw_df.isnull().sum())
"""))
cells.append(nbf.v4.new_code_cell("""raw_df.describe()
"""))

# ── Preprocess ────────────────────────────────────────────────────────
cells.append(nbf.v4.new_markdown_cell("## 3. Data Preprocessing & Cleaning"))
cells.append(nbf.v4.new_code_cell("""df = preprocess_data(raw_df)
print(f"Cleaned dataset: {df.shape}")
df.head()
"""))
cells.append(nbf.v4.new_code_cell("""# Top countries by transactions
print("Top 10 Countries:")
print(df["Country"].value_counts().head(10))
"""))
cells.append(nbf.v4.new_code_cell("""# Transaction volume over time
monthly = df.resample("M", on="InvoiceDate")["InvoiceNo"].nunique()
fig, ax = plt.subplots(figsize=(12, 4))
ax.plot(monthly.index, monthly.values, marker="o", color="#3498DB", linewidth=2)
ax.fill_between(monthly.index, monthly.values, alpha=0.2, color="#3498DB")
ax.set_title("Monthly Unique Transactions Over Time", fontsize=14, fontweight="bold")
ax.set_xlabel("Month")
ax.set_ylabel("Unique Invoices")
plt.tight_layout()
plt.savefig("../visuals/0_monthly_transactions.png", dpi=150, bbox_inches="tight")
plt.show()
print("✅ Chart saved")
"""))

# ── Feature Engineering ───────────────────────────────────────────────
cells.append(nbf.v4.new_markdown_cell("""## 4. Feature Engineering: Computing RFM Metrics

This is the **core feature engineering step**.  
We aggregate each customer's transaction history into 3 powerful features.
"""))
cells.append(nbf.v4.new_code_cell("""rfm = compute_rfm(df)
rfm.head(10)
"""))
cells.append(nbf.v4.new_code_cell("""# Distribution plots
fig, axes = plt.subplots(1, 3, figsize=(16, 5))
metrics = [
    ("Recency",   "Days Since Last Purchase", "#E74C3C"),
    ("Frequency", "Number of Orders",         "#3498DB"),
    ("Monetary",  "Total Spend (£)",           "#2ECC71"),
]
for ax, (col, label, color) in zip(axes, metrics):
    data = rfm[col]
    cap = data.quantile(0.99)
    ax.hist(data[data <= cap], bins=40, color=color, alpha=0.85, edgecolor="white")
    ax.axvline(data.median(), color="black", linestyle="--", linewidth=1.5,
               label=f"Median: {data.median():.1f}")
    ax.set_title(col, fontweight="bold")
    ax.set_xlabel(label)
    ax.set_ylabel("# Customers")
    ax.legend()
plt.suptitle("RFM Metric Distributions", fontsize=15, fontweight="bold", y=1.03)
plt.tight_layout()
plt.savefig("../visuals/nb_rfm_distributions.png", dpi=150, bbox_inches="tight")
plt.show()
"""))

# ── Scoring ───────────────────────────────────────────────────────────
cells.append(nbf.v4.new_markdown_cell("""## 5. RFM Scoring (Quartile-Based, 1–4)

Each metric is divided into **4 equal quartiles**.

| Score | Meaning |
|-------|---------|
| 4     | Best quartile |
| 3     | Above average |
| 2     | Below average |
| 1     | Worst quartile |

> **Note:** For Recency, score 4 = bought most recently (lowest days).
"""))
cells.append(nbf.v4.new_code_cell("""rfm = assign_rfm_scores(rfm)
rfm[["CustomerID","Recency","Frequency","Monetary","R_Score","F_Score","M_Score","RFM_Score","RFM_Total"]].head(15)
"""))
cells.append(nbf.v4.new_code_cell("""# Validate scoring makes sense
print("Score Validation — Avg R/F/M by total RFM score:")
print(get_rfm_quantile_summary(rfm))
"""))
cells.append(nbf.v4.new_code_cell("""# Score bar charts
fig, axes = plt.subplots(1, 3, figsize=(14, 5))
score_info = [("R_Score","Recency Score","#E74C3C"),
              ("F_Score","Frequency Score","#3498DB"),
              ("M_Score","Monetary Score","#2ECC71")]
for ax, (col, title, color) in zip(axes, score_info):
    counts = rfm[col].value_counts().sort_index()
    bars = ax.bar(counts.index, counts.values, color=color, edgecolor="white", alpha=0.85)
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height()+5,
                f"{int(bar.get_height()):,}", ha="center", fontsize=9)
    ax.set_title(title, fontweight="bold")
    ax.set_xticks([1,2,3,4])
    ax.set_xlabel("Score (1=Worst, 4=Best)")
    ax.set_ylabel("Customers")
plt.suptitle("Score Distributions", fontsize=15, fontweight="bold")
plt.tight_layout()
plt.savefig("../visuals/nb_scores.png", dpi=150, bbox_inches="tight")
plt.show()
"""))

# ── Segmentation ─────────────────────────────────────────────────────
cells.append(nbf.v4.new_markdown_cell("""## 6. Customer Segmentation

We apply **rule-based logic** to map RFM score combinations to human-friendly segment names.
"""))
cells.append(nbf.v4.new_code_cell("""rfm = label_segments(rfm)
rfm[["CustomerID","R_Score","F_Score","M_Score","RFM_Total","Segment"]].head(20)
"""))
cells.append(nbf.v4.new_code_cell("""segment_report = generate_segment_report(rfm)
segment_report
"""))
cells.append(nbf.v4.new_code_cell("""# Pie chart
counts = rfm["Segment"].value_counts()
SEGMENT_COLORS = {
    "Champions":"#2ECC71","Loyal Customers":"#F1C40F","Potential Loyalists":"#3498DB",
    "New Customers":"#1ABC9C","Promising":"#9B59B6","At Risk":"#E67E22",
    "About to Sleep":"#E74C3C","Can't Lose Them":"#C0392B","Hibernating":"#95A5A6","Lost":"#7F8C8D"
}
colors = [SEGMENT_COLORS.get(s,"#BDC3C7") for s in counts.index]
fig, ax = plt.subplots(figsize=(10, 8))
ax.pie(counts.values, labels=counts.index, colors=colors,
       autopct="%1.1f%%", startangle=140, pctdistance=0.82,
       wedgeprops=dict(edgecolor="white", linewidth=1.5))
ax.set_title("Customer Segment Distribution", fontsize=16, fontweight="bold")
plt.tight_layout()
plt.savefig("../visuals/nb_segment_pie.png", dpi=150, bbox_inches="tight")
plt.show()
"""))
cells.append(nbf.v4.new_code_cell("""# Heatmap
heat = rfm.groupby("Segment")[["R_Score","F_Score","M_Score"]].mean().round(2)
heat = heat.sort_values("R_Score", ascending=False)
fig, ax = plt.subplots(figsize=(8, 7))
sns.heatmap(heat, annot=True, fmt=".2f", cmap="RdYlGn",
            linewidths=0.5, vmin=1, vmax=4, ax=ax,
            annot_kws={"size": 12, "weight": "bold"})
ax.set_title("Average RFM Scores by Segment\\n(1=Worst → 4=Best)", fontsize=14, fontweight="bold")
plt.xticks(rotation=0); plt.yticks(rotation=0)
plt.tight_layout()
plt.savefig("../visuals/nb_heatmap.png", dpi=150, bbox_inches="tight")
plt.show()
"""))
cells.append(nbf.v4.new_code_cell("""# Revenue by segment
rev = rfm.groupby("Segment")["Monetary"].sum().sort_values(ascending=True)
colors = [SEGMENT_COLORS.get(s,"#BDC3C7") for s in rev.index]
fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.barh(rev.index, rev.values, color=colors, edgecolor="white")
for bar in bars:
    ax.text(bar.get_width() + rev.max()*0.01, bar.get_y()+bar.get_height()/2,
            f"£{bar.get_width():,.0f}", va="center", fontsize=9)
ax.set_xlabel("Total Revenue (£)"); ax.set_title("Revenue by Segment", fontsize=14, fontweight="bold")
ax.set_xlim(0, rev.max()*1.2)
plt.tight_layout()
plt.savefig("../visuals/nb_revenue.png", dpi=150, bbox_inches="tight")
plt.show()
"""))

# ── Marketing ─────────────────────────────────────────────────────────
cells.append(nbf.v4.new_markdown_cell("## 7. Marketing Strategies by Segment"))
cells.append(nbf.v4.new_code_cell("""for _, row in segment_report.iterrows():
    seg  = row["Segment"]
    info = MARKETING_STRATEGIES.get(seg, {})
    print(f"\\n{'='*55}")
    print(f"{info.get('emoji','')}  {seg.upper()}")
    print(f"   Customers: {int(row['Customer_Count']):,}  |  Avg Spend: £{row['Avg_Monetary']:,.2f}  |  Revenue Share: {row['Revenue_Share_%']}%")
    print(f"   {info.get('description','')}")
    print(f"   Channel : {info.get('channel','')}")
    print(f"   Offer   : {info.get('discount','')}")
    print("   Strategies:")
    for s in info.get("strategy", []):
        print(f"     • {s}")
"""))

# ── Export ────────────────────────────────────────────────────────────
cells.append(nbf.v4.new_markdown_cell("## 8. Export Results"))
cells.append(nbf.v4.new_code_cell("""os.makedirs("../outputs", exist_ok=True)
rfm.to_csv("../outputs/rfm_segments.csv", index=False)
segment_report.to_csv("../outputs/segment_summary.csv", index=False)
print("✅ Exported:")
print("   → outputs/rfm_segments.csv")
print("   → outputs/segment_summary.csv")
rfm.head(5)
"""))

cells.append(nbf.v4.new_markdown_cell("""## 9. Conclusion

### Key Takeaways

1. **Feature Engineering**: We transformed raw transaction logs into 3 meaningful features (R, F, M) that capture the full lifecycle of customer relationships.

2. **Segmentation Logic**: Rule-based scoring provides **interpretable, actionable** segments — unlike black-box clustering.

3. **Business Value**: Each segment has a tailored marketing playbook, enabling personalized outreach at scale.

### Next Steps

- **A/B Testing**: Run campaigns per segment and measure uplift
- **Advanced Segmentation**: Try K-Means clustering on RFM scores for data-driven groups
- **Predictive CLV**: Build a model to predict future customer lifetime value
- **Churn Prediction**: Use RFM features to predict which customers will churn

---
*End of Notebook — RFM Customer Segmentation Project*
"""))

nb.cells = cells
nb.metadata.kernelspec = {
    "display_name": "Python 3",
    "language": "python",
    "name": "python3"
}

import json
with open("/home/claude/rfm_customer_segmentation/notebooks/rfm_analysis.ipynb", "w") as f:
    json.dump(nbf.writes(nb), f) if False else f.write(nbf.writes(nb))

print("✅ Notebook written")
