def generate_rfm_story(rfm_df):
    """
    Generates human-readable RFM cluster stories
    Returns: dict {cluster_id: story}
    """

    cluster_stats = rfm_df.groupby("Cluster")[["Recency", "Frequency", "Monetary"]].mean()

    # Global medians for comparison
    medians = rfm_df[["Recency", "Frequency", "Monetary"]].median()

    stories = {}

    for cluster, row in cluster_stats.iterrows():
        tags = []
        tone = []
        actions = []

        # Recency (lower = better)
        if row["Recency"] < medians["Recency"]:
            tone.append("recently active")
        else:
            tone.append("inactive for a while")
            actions.append("run reactivation campaigns")

        # Frequency
        if row["Frequency"] > medians["Frequency"]:
            tags.append("frequent buyers")
        else:
            tags.append("occasional buyers")
            actions.append("increase engagement")

        # Monetary
        if row["Monetary"] > medians["Monetary"]:
            tags.append("high spenders")
            actions.append("upsell premium products")
        else:
            tags.append("low spenders")
            actions.append("offer discounts or bundles")

        # Auto persona naming
        if row["Frequency"] > medians["Frequency"] and row["Monetary"] > medians["Monetary"]:
            persona = "💎 VIP Customers"
        elif row["Recency"] > medians["Recency"] and row["Frequency"] < medians["Frequency"]:
            persona = "⚠️ At-Risk Customers"
        elif row["Frequency"] > medians["Frequency"]:
            persona = "🔁 Loyal Customers"
        else:
            persona = "🌱 Potential Customers"

        story = (
            f"**{persona}** — These customers are {', '.join(tags)} and are "
            f"{', '.join(tone)}. Recommended actions: {', '.join(actions)}."
        )

        stories[cluster] = story

    return stories