"""
segmentation.py
---------------
Labels each customer into a named segment based on their RFM scores,
and maps marketing strategies to each segment.
"""

import pandas as pd


# ─────────────────────────────────────────────────────────────────
# Segmentation Rules
# ─────────────────────────────────────────────────────────────────

def assign_segment(row):
    """
    Rule-based segmentation using R_Score, F_Score, M_Score.

    Rules are evaluated top-to-bottom; first match wins.
    """
    r, f, m = row["R_Score"], row["F_Score"], row["M_Score"]

    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"

    elif r >= 3 and f >= 3 and m >= 3:
        return "Loyal Customers"

    elif r >= 3 and f <= 2:
        return "Potential Loyalists"

    elif r == 4 and f == 1:
        return "New Customers"

    elif r >= 3 and f >= 3 and m <= 2:
        return "Promising"

    elif r == 2 and f >= 3 and m >= 3:
        return "At Risk"

    elif r == 2 and f <= 2 and m <= 2:
        return "About to Sleep"

    elif r <= 1 and f >= 3 and m >= 3:
        return "Can't Lose Them"

    elif r <= 1 and f >= 2:
        return "Hibernating"

    else:
        return "Lost"


# ─────────────────────────────────────────────────────────────────
# Marketing Strategy Map
# ─────────────────────────────────────────────────────────────────

MARKETING_STRATEGIES = {
    "Champions": {
        "emoji": "🏆",
        "description": "Best customers — buy recently, often, and spend the most.",
        "strategy": [
            "Reward them with exclusive loyalty points.",
            "Ask for product reviews and testimonials.",
            "Give early access to new product launches.",
            "Offer a VIP membership tier.",
        ],
        "channel": "Email, Push Notification",
        "discount": "5–10% VIP discount",
    },
    "Loyal Customers": {
        "emoji": "💛",
        "description": "Buy regularly and spend well, just slightly less recent.",
        "strategy": [
            "Upsell higher-value or premium products.",
            "Introduce a referral rewards program.",
            "Send personalized thank-you notes.",
            "Offer a loyalty card or subscription plan.",
        ],
        "channel": "Email, SMS",
        "discount": "10–15% loyalty reward",
    },
    "Potential Loyalists": {
        "emoji": "🌟",
        "description": "Recent buyers with potential to become loyal.",
        "strategy": [
            "Offer a membership or loyalty program.",
            "Send product recommendations based on past purchases.",
            "Follow up with onboarding emails.",
            "Provide a 'buy again' discount.",
        ],
        "channel": "Email, Retargeting Ads",
        "discount": "15% on second purchase",
    },
    "New Customers": {
        "emoji": "🆕",
        "description": "Just made their first purchase very recently.",
        "strategy": [
            "Send a warm welcome email series.",
            "Provide tutorials or product guides.",
            "Offer a first-time buyer discount on next order.",
            "Invite to follow on social media.",
        ],
        "channel": "Email, Social Media",
        "discount": "20% welcome discount",
    },
    "Promising": {
        "emoji": "🌱",
        "description": "Active but haven't spent much yet.",
        "strategy": [
            "Showcase best-selling products.",
            "Highlight value packs or bundles.",
            "Send limited-time flash sale offers.",
        ],
        "channel": "Email, Push Notification",
        "discount": "Bundle offer (buy 2, get 1 free)",
    },
    "At Risk": {
        "emoji": "⚠️",
        "description": "Were good customers but haven't returned recently.",
        "strategy": [
            "Send personalized win-back email campaign.",
            "Offer a targeted discount on their favorite category.",
            "Ask what went wrong — feedback survey with incentive.",
            "Remind them of what they're missing.",
        ],
        "channel": "Email, SMS",
        "discount": "25% win-back discount",
    },
    "About to Sleep": {
        "emoji": "🔥",
        "description": "Below-average recency and frequency — fading away.",
        "strategy": [
            "Share popular or trending products.",
            "Send a 'We miss you' campaign.",
            "Highlight new arrivals since their last visit.",
        ],
        "channel": "Email",
        "discount": "20% re-engagement offer",
    },
    "Can't Lose Them": {
        "emoji": "🚨",
        "description": "Were big spenders but haven't bought in a long time.",
        "strategy": [
            "Call them directly if possible (high-value accounts).",
            "Send a high-value win-back offer.",
            "Invite to an exclusive event or product launch.",
            "Offer a substantial discount or free gift.",
        ],
        "channel": "Email, Phone, Direct Mail",
        "discount": "30% high-value win-back",
    },
    "Hibernating": {
        "emoji": "😴",
        "description": "Low across all metrics — nearly lost.",
        "strategy": [
            "Send a big reactivation discount.",
            "Run a 'We want you back' drip campaign.",
            "Offer a free product with minimum spend.",
        ],
        "channel": "Email",
        "discount": "35% reactivation discount",
    },
    "Lost": {
        "emoji": "❌",
        "description": "Lowest scores across all three dimensions.",
        "strategy": [
            "Low-cost win-back attempt with email.",
            "If no response, move to suppression list.",
            "Consider survey: 'What would bring you back?'",
        ],
        "channel": "Email only",
        "discount": "40% last-chance offer",
    },
}


def label_segments(rfm):
    """
    Apply segment labels to the RFM DataFrame.

    Returns
    -------
    pd.DataFrame : rfm with Segment column added
    """
    print("\n🏷️  Assigning customer segments...")
    rfm["Segment"] = rfm.apply(assign_segment, axis=1)

    segment_counts = rfm["Segment"].value_counts()
    print("\n📋 Segment Distribution:")
    for seg, count in segment_counts.items():
        pct = count / len(rfm) * 100
        emoji = MARKETING_STRATEGIES.get(seg, {}).get("emoji", "•")
        print(f"   {emoji} {seg:<22} {count:>5,} customers ({pct:.1f}%)")

    return rfm


def generate_segment_report(rfm):
    """
    Generate a summary DataFrame with per-segment stats.

    Returns
    -------
    pd.DataFrame : Segment summary with avg R/F/M, count, revenue share
    """
    summary = rfm.groupby("Segment").agg(
        Customer_Count  = ("CustomerID",  "count"),
        Avg_Recency     = ("Recency",     "mean"),
        Avg_Frequency   = ("Frequency",   "mean"),
        Avg_Monetary    = ("Monetary",    "mean"),
        Total_Revenue   = ("Monetary",    "sum"),
        Avg_RFM_Score   = ("RFM_Total",   "mean"),
    ).round(2).reset_index()

    total_revenue = summary["Total_Revenue"].sum()
    summary["Revenue_Share_%"] = (summary["Total_Revenue"] / total_revenue * 100).round(2)

    # Add marketing info
    summary["Emoji"]    = summary["Segment"].map(lambda s: MARKETING_STRATEGIES.get(s, {}).get("emoji", ""))
    summary["Discount"] = summary["Segment"].map(lambda s: MARKETING_STRATEGIES.get(s, {}).get("discount", ""))
    summary["Channel"]  = summary["Segment"].map(lambda s: MARKETING_STRATEGIES.get(s, {}).get("channel", ""))

    summary = summary.sort_values("Total_Revenue", ascending=False)

    print("\n💰 Segment Revenue Summary:")
    print(summary[["Emoji", "Segment", "Customer_Count", "Avg_Monetary", "Total_Revenue", "Revenue_Share_%"]].to_string(index=False))

    return summary
