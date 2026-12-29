"""
rfm_analysis.py
---------------
Core RFM computation module.

Computes:
  - Recency   : Days since last purchase (lower = better)
  - Frequency : Number of unique invoices (higher = better)
  - Monetary  : Total spend (higher = better)

Then assigns quartile-based scores (1–4) for each dimension.
"""

import pandas as pd
import numpy as np


def compute_rfm(df, snapshot_date=None):
    """
    Compute RFM metrics for each customer.

    Parameters
    ----------
    df : pd.DataFrame
        Cleaned transaction data with columns:
        CustomerID, InvoiceDate, InvoiceNo, TotalPrice

    snapshot_date : datetime, optional
        The reference date for recency calculation.
        Defaults to 1 day after the last transaction date.

    Returns
    -------
    pd.DataFrame : One row per customer with R, F, M values
    """
    if snapshot_date is None:
        snapshot_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)

    print(f"\n📅 Snapshot date for Recency: {snapshot_date.date()}")

    rfm = df.groupby("CustomerID").agg(
        Recency   = ("InvoiceDate",  lambda x: (snapshot_date - x.max()).days),
        Frequency = ("InvoiceNo",    "nunique"),
        Monetary  = ("TotalPrice",   "sum"),
    ).reset_index()

    rfm["Monetary"] = rfm["Monetary"].round(2)

    print(f"\n📊 RFM Summary Statistics:")
    print(rfm[["Recency", "Frequency", "Monetary"]].describe().round(2).to_string())

    return rfm


def assign_rfm_scores(rfm):
    """
    Assign quartile-based scores (1–4) to each RFM dimension.

    Scoring logic:
    - Recency   : Lower days = better → score 4 is most recent
    - Frequency : Higher count = better → score 4 buys most often
    - Monetary  : Higher spend = better → score 4 spends most

    Returns
    -------
    pd.DataFrame : rfm with R_Score, F_Score, M_Score, RFM_Score columns
    """
    print("\n🎯 Assigning RFM scores (1–4 scale)...")

    # Recency: lower is better → reverse labels
    rfm["R_Score"] = pd.qcut(rfm["Recency"], q=4, labels=[4, 3, 2, 1]).astype(int)

    # Frequency and Monetary: higher is better
    # Use rank-based approach to handle ties
    rfm["F_Score"] = pd.qcut(
        rfm["Frequency"].rank(method="first"), q=4, labels=[1, 2, 3, 4]
    ).astype(int)

    rfm["M_Score"] = pd.qcut(
        rfm["Monetary"].rank(method="first"), q=4, labels=[1, 2, 3, 4]
    ).astype(int)

    # Combined RFM Score string (e.g. "443")
    rfm["RFM_Score"] = (
        rfm["R_Score"].astype(str)
        + rfm["F_Score"].astype(str)
        + rfm["M_Score"].astype(str)
    )

    # Numeric total score (sum, 3–12)
    rfm["RFM_Total"] = rfm["R_Score"] + rfm["F_Score"] + rfm["M_Score"]

    print(f"   Score range: {rfm['RFM_Total'].min()} – {rfm['RFM_Total'].max()}")
    print(f"   Score distribution:\n{rfm['RFM_Total'].value_counts().sort_index().to_string()}")

    return rfm


def get_rfm_quantile_summary(rfm):
    """
    Return a summary table of average R, F, M values per score level.
    Useful for validating that scoring is monotonically sensible.
    """
    summary = rfm.groupby("RFM_Total")[["Recency", "Frequency", "Monetary"]].mean().round(2)
    summary.index.name = "RFM_Total_Score"
    return summary
