"""
main.py
-------
End-to-end RFM Customer Segmentation Pipeline

Run this script to:
1. Load / download the UCI Online Retail Dataset
2. Preprocess and clean the data
3. Compute RFM metrics per customer
4. Assign RFM scores (1–4 quartile scale)
5. Label customers into segments
6. Generate a segment report with marketing strategies
7. Export results to CSV
8. Generate all visualizations
"""

import os
import sys
import pandas as pd

# ── Make sure src/ is importable ──────────────────────────────────
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from data_loader     import download_dataset, load_data, preprocess_data
from rfm_analysis    import compute_rfm, assign_rfm_scores, get_rfm_quantile_summary
from segmentation    import label_segments, generate_segment_report, MARKETING_STRATEGIES
from visualizations  import generate_all_visuals

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def print_banner():
    print("=" * 65)
    print("  🛒  RFM Customer Segmentation — End-to-End Pipeline")
    print("=" * 65)


def print_marketing_playbook(segment_report):
    """Pretty-print the marketing strategy for each segment."""
    print("\n" + "=" * 65)
    print("  📣  MARKETING PLAYBOOK BY SEGMENT")
    print("=" * 65)

    for _, row in segment_report.iterrows():
        seg = row["Segment"]
        info = MARKETING_STRATEGIES.get(seg, {})
        emoji = info.get("emoji", "•")
        desc  = info.get("description", "")
        strats = info.get("strategy", [])
        channel = info.get("channel", "")
        discount = info.get("discount", "")

        print(f"\n{emoji}  {seg.upper()}")
        print(f"   Customers : {int(row['Customer_Count']):,}  |  "
              f"Avg Spend: £{row['Avg_Monetary']:,.2f}  |  "
              f"Revenue Share: {row['Revenue_Share_%']}%")
        print(f"   📝 {desc}")
        print(f"   📢 Channel : {channel}")
        print(f"   🏷️  Offer   : {discount}")
        print("   💡 Strategies:")
        for s in strats:
            print(f"      • {s}")


def run_pipeline():
    print_banner()

    # ── Step 1: Load Data ────────────────────────────────────────
    print("\n[1/6] 📥 Loading Data")
    download_dataset()
    raw_df = load_data()

    # ── Step 2: Preprocess ───────────────────────────────────────
    print("\n[2/6] 🧹 Preprocessing")
    clean_df = preprocess_data(raw_df)

    # ── Step 3: Compute RFM ─────────────────────────────────────
    print("\n[3/6] 📐 Computing RFM Metrics")
    rfm = compute_rfm(clean_df)

    # ── Step 4: Score ────────────────────────────────────────────
    print("\n[4/6] 🎯 Scoring Customers")
    rfm = assign_rfm_scores(rfm)

    print("\n📊 Score Validation (avg R/F/M by total RFM score):")
    print(get_rfm_quantile_summary(rfm).to_string())

    # ── Step 5: Segment ──────────────────────────────────────────
    print("\n[5/6] 🏷️  Segmenting Customers")
    rfm = label_segments(rfm)

    # ── Step 6: Report & Export ──────────────────────────────────
    print("\n[6/6] 📤 Generating Reports & Visuals")
    segment_report = generate_segment_report(rfm)

    # Save full RFM table
    rfm_output = os.path.join(OUTPUT_DIR, "rfm_segments.csv")
    rfm.to_csv(rfm_output, index=False)
    print(f"\n✅ Full RFM data exported → {rfm_output}")

    # Save segment summary
    summary_output = os.path.join(OUTPUT_DIR, "segment_summary.csv")
    segment_report.to_csv(summary_output, index=False)
    print(f"✅ Segment summary exported → {summary_output}")

    # Visualizations
    generate_all_visuals(rfm)

    # Marketing playbook print
    print_marketing_playbook(segment_report)

    print("\n" + "=" * 65)
    print("  ✅  Pipeline complete! Check outputs/ and visuals/ folders.")
    print("=" * 65)

    return rfm, segment_report


if __name__ == "__main__":
    rfm, report = run_pipeline()
