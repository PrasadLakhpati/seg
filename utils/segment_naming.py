def auto_segment_naming(rfm_df):
    cluster_stats = rfm_df.groupby("Cluster")[["Recency", "Frequency", "Monetary"]].mean()
    medians = rfm_df[["Recency", "Frequency", "Monetary"]].median()

    segment_names = {}

    for cluster, row in cluster_stats.iterrows():

        if row["Recency"] < medians["Recency"] and \
           row["Frequency"] > medians["Frequency"] and \
           row["Monetary"] > medians["Monetary"]:
            name = "💎 VIP Champions"

        elif row["Recency"] < medians["Recency"] and \
             row["Frequency"] > medians["Frequency"]:
            name = "🔁 Loyal Customers"

        elif row["Recency"] > medians["Recency"] and \
             row["Frequency"] < medians["Frequency"]:
            name = "⚠️ Churn Risk"

        elif row["Monetary"] > medians["Monetary"]:
            name = "💰 Big Spenders"

        else:
            name = "🌱 Growth Potential"

        segment_names[cluster] = name

    return segment_names