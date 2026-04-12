import joblib
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns
from utils.charts import show_chart_with_ai
import pandas as pd
from sklearn.decomposition import PCA
import plotly.express as px
from mpl_toolkits.mplot3d import Axes3D
import numpy as np


def analytics_page():
    st.title("📊 Analytics Dashboard")

    # Check if data exists
    if "analytics_data" not in st.session_state:
        st.warning("⚠️ Please run a prediction first to generate analytics.")
        return

    df = st.session_state["analytics_data"]
    dataset = st.session_state.get("dataset_type", "unknown")
    X_scaled = st.session_state.get("X_scaled")

    st.success(f"Loaded dataset: {dataset.upper()}")

    # ============================
    # GROCERY DATA CHARTS
    # ============================
    if dataset == "grocery":


        # Chart — Correlation Matrix (Heatmap)
        cols = ['Age', 'Recency', 'Total_Spending', 'NumStorePurchases']
        corr = df[cols].corr()

        fig_corr, ax_corr = plt.subplots()
        sns.heatmap(corr, annot=True, cmap="coolwarm", ax=ax_corr)

        ax_corr.set_title("Correlation Matrix")

        # ==== AI-Friendly Flattened Correlations ====
        # Convert matrix into readable pairs for AI
        pairs = []
        values = []

        for i in range(len(cols)):
            for j in range(i + 1, len(cols)):  # avoid duplicates
                pairs.append(f"{cols[i]} vs {cols[j]}")
                values.append(round(corr.iloc[i, j], 3))


        show_chart_with_ai(
            fig_corr,
            "Correlation Matrix",
            pairs,      # feature pairs
            values,     # correlation strength
            key="correlation_matrix_heatmap"
        )

       

        #PCA Scatter Plot
        # ===== PCA =====
        pca = PCA(n_components=2)
        pca_data = pca.fit_transform(X_scaled)

        df["PCA1"], df["PCA2"] = pca_data[:, 0], pca_data[:, 1]

        # ===== Interactive Scatter =====
        fig_pca = px.scatter(
            df,
            x="PCA1",
            y="PCA2",
            color=df["Cluster"].astype(str),
            title="Customer Segments Visualization using PCA",
            hover_data=["Age", "Income", "Total_Spending", "Cluster"]
        )

        fig_pca.update_layout(
            legend_title="Cluster",
            template="plotly_white"
        )
        # ================================
        # 1️⃣ Cluster Profiling (LOGIC ONLY)
        # ================================
        cluster_profile = df.groupby("Cluster").agg({
            "Age": "mean",
            "Income": "mean",
            "Total_Spending": "mean",
            "NumWebPurchases": "mean",
            "Recency": "mean"
        }).round(1)

        personas = {}

        for cluster, row in cluster_profile.iterrows():
            tags = []

            # Income
            if row["Income"] > df["Income"].median():
                tags.append("High-income")
            else:
                tags.append("Mid/Low-income")

            # Spending
            if row["Total_Spending"] > df["Total_Spending"].median():
                tags.append("Big spenders")
            else:
                tags.append("Low spenders")

            # Age
            if row["Age"] < 35:
                tags.append("Young adults")
            elif row["Age"] > 55:
                tags.append("Older customers")

            # Digital behavior
            if row["NumWebPurchases"] > df["NumWebPurchases"].median():
                tags.append("Digital shoppers")

            # Recency (churn risk)
            if row["Recency"] > df["Recency"].median():
                tags.append("At-risk customers")

            personas[cluster] = ", ".join(tags)


        # ================================
        # 2️⃣ Render PCA Chart ONCE
        # ================================
        labels = [f"Cluster {c}" for c in personas.keys()]
        values = list(personas.values())

        show_chart_with_ai(
            fig_pca,
            "Customer Segments Visualization using PCA",
            labels,
            values,
            key="pca_cluster_personas"
        )




        # ================================
        # 3️⃣ Render ALL Personas ONCE
        # ================================
        st.subheader("🧠 Auto-Generated Customer Personas")

        st.markdown("""
        <div style="background-color:#1e1e2e; border-left:5px solid #7c3aed; border-radius:8px; padding:20px 24px; margin-bottom:12px;">
            <h3 style="color:#a78bfa; margin:0 0 8px 0;">🏷️ Cluster 0: Budget Occasional Buyers</h3>
            <p style="color:#e2e8f0; font-size:15px; line-height:1.7; margin:0;">
                These customers spend relatively low amounts and purchase occasionally.<br>
                They are price-sensitive and respond well to discounts and bundle offers.<br>
                <strong style="color:#a78bfa;">Strategy:</strong> Use promotional campaigns to increase basket size.
            </p>
        </div>

        <div style="background-color:#1e1e2e; border-left:5px solid #7c3aed; border-radius:8px; padding:20px 24px; margin-bottom:12px;">
            <h3 style="color:#a78bfa; margin:0 0 8px 0;">🏷️ Cluster 1: Mature Moderate Spenders</h3>
            <p style="color:#e2e8f0; font-size:15px; line-height:1.7; margin:0;">
                Older customers with steady moderate spending.<br>
                They are consistent but not highly engaged.<br>
                <strong style="color:#a78bfa;">Strategy:</strong> Offer loyalty programs to improve retention.
            </p>
        </div>

        <div style="background-color:#1e1e2e; border-left:5px solid #7c3aed; border-radius:8px; padding:20px 24px; margin-bottom:12px;">
            <h3 style="color:#a78bfa; margin:0 0 8px 0;">🏷️ Cluster 2: High-Value Loyal Customers</h3>
            <p style="color:#e2e8f0; font-size:15px; line-height:1.7; margin:0;">
                Top spending customers with high purchase frequency.<br>
                They are your core revenue drivers.<br>
                <strong style="color:#a78bfa;">Strategy:</strong> VIP treatment, exclusive offers, early access campaigns.
            </p>
        </div>

        <div style="background-color:#1e1e2e; border-left:5px solid #7c3aed; border-radius:8px; padding:20px 24px; margin-bottom:12px;">
            <h3 style="color:#a78bfa; margin:0 0 8px 0;">🏷️ Cluster 3: At-Risk Customers</h3>
            <p style="color:#e2e8f0; font-size:15px; line-height:1.7; margin:0;">
                Customers with moderate spending but high recency (haven't purchased recently).<br>
                They may churn if not re-engaged.<br>
                <strong style="color:#a78bfa;">Strategy:</strong> Send win-back campaigns and personalized offers.
            </p>
        </div>

        <div style="background-color:#1e1e2e; border-left:5px solid #7c3aed; border-radius:8px; padding:20px 24px; margin-bottom:12px;">
            <h3 style="color:#a78bfa; margin:0 0 8px 0;">🏷️ Cluster 4: Premium Active Shoppers</h3>
            <p style="color:#e2e8f0; font-size:15px; line-height:1.7; margin:0;">
                High spending and highly active shoppers.<br>
                Very engaged and responsive.<br>
                <strong style="color:#a78bfa;">Strategy:</strong> Upsell premium products and cross-sell.
            </p>
        </div>

        <div style="background-color:#1e1e2e; border-left:5px solid #7c3aed; border-radius:8px; padding:20px 24px; margin-bottom:12px;">
            <h3 style="color:#a78bfa; margin:0 0 8px 0;">🏷️ Cluster 5: Dormant High-Value Customers</h3>
            <p style="color:#e2e8f0; font-size:15px; line-height:1.7; margin:0;">
                Previously high-value customers who haven't purchased recently.<br>
                High risk of churn.<br>
                <strong style="color:#a78bfa;">Strategy:</strong> Reactivation campaigns with strong incentives.
            </p>
        </div>
        """, unsafe_allow_html=True)


        # Chart — Age Distribution (Histogram + KDE like seaborn)
        age_values = df["Age"].dropna()

        fig_age, ax_age = plt.subplots()
        sns.histplot(age_values, bins=30, kde=True, ax=ax_age)

        ax_age.set_title("Age Distribution")
        ax_age.set_xlabel("Age")
        ax_age.set_ylabel("Number of Customers")

        show_chart_with_ai(
            fig_age,
            "Age Distribution",
            age_values.tolist(),   # raw data for AI insights
            None,                  # histogram doesn't have fixed y values
            key="age_distribution_chart"
        )


        # Chart — Total Spending Distribution (Histogram + KDE)
        spending_values = df["Total_Spending"].dropna()

        fig_spend, ax_spend = plt.subplots()
        sns.histplot(spending_values, bins=30, kde=True, ax=ax_spend)

        ax_spend.set_title("Total Spending Distribution")
        ax_spend.set_xlabel("Total Spending ($)")
        ax_spend.set_ylabel("Number of Customers")

        show_chart_with_ai(
            fig_spend,
            "Total Spending Distribution",
            spending_values.tolist(),   # raw data for AI insights
            None,                       # histogram has no fixed y values
            key="total_spending_distribution_chart"
        )

    
        # Chart — Average Total Spending by Education Level (Bar Chart)
        group1 = (
            df.groupby("Education")["Total_Spending"]
            .mean()
            .sort_values(ascending=False)
        )

        fig_bar1, ax_bar1 = plt.subplots()
        ax_bar1.bar(group1.index.astype(str), group1.values)

        ax_bar1.set_title("Average Total Spending by Education Level")
        ax_bar1.set_xlabel("Education Level")
        ax_bar1.set_ylabel("Average Total Spending ($)")
        ax_bar1.tick_params(axis="x", rotation=45)

        show_chart_with_ai(
            fig_bar1,
            "Average Total Spending by Education Level",
            group1.index.tolist(),   # education levels
            group1.values.tolist(),  # avg spending
            key="avg_spending_by_education_bar"
        )



    # ============================
    # CLOTH DATA CHARTS
    # ============================
    elif dataset == "cloth":
        rfm = df[["Recency", "Frequency", "Monetary", "Cluster"]].drop_duplicates().reset_index(drop=True)
        scaler = joblib.load("models/cloth/scaler.pkl")
        kmeans = joblib.load("models/cloth/model.pkl")

        if X_scaled is None:
            from sklearn.preprocessing import StandardScaler
            X = rfm[['Recency', 'Frequency', 'Monetary']]
            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(X)


        # RMF cluster heatmap
        cluster_means = rfm.groupby('Cluster')[['Recency', 'Frequency', 'Monetary']].mean()
        cluster_means_normalized = (cluster_means - cluster_means.min()) / (
            cluster_means.max() - cluster_means.min()
        )

        fig_heatmap = plt.figure(figsize=(8, 6))
        sns.heatmap(
            cluster_means_normalized.T,
            annot=True,
            fmt='.2f',
            cmap='YlOrRd',
            cbar_kws={'label': 'Normalized Value'}
        )

        plt.title('Cluster Characteristics Heatmap (Normalized)', fontweight='bold')
        plt.xlabel('Cluster')
        plt.ylabel('RFM Metric')
        plt.tight_layout()
        show_chart_with_ai(fig_heatmap, "RFM Cluster Heatmap", [], [], key="rfm_heatmap")

        # Chart — 3D Cluster Visualization (Recency, Frequency, Monetary)
        fig_3d = plt.figure(figsize=(8, 6))
        ax = fig_3d.add_subplot(111, projection='3d')

        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A']

        for cluster_id in sorted(rfm['Cluster'].unique()):
            cluster_data = X_scaled[rfm['Cluster'] == cluster_id]
            ax.scatter(
                cluster_data[:, 0],
                cluster_data[:, 1],
                cluster_data[:, 2],
                label=f'Cluster {cluster_id}',
                alpha=0.6,
                s=50,
                color=colors[cluster_id] if cluster_id < len(colors) else '#808080'
            )

        # Centroids
        centers_scaled = scaler.transform(kmeans.cluster_centers_)
        ax.scatter(
            centers_scaled[:, 0],
            centers_scaled[:, 1],
            centers_scaled[:, 2],
            marker='*',
            s=500,
            c='gold',
            edgecolors='black',
            linewidth=2,
            label='Centroids'
        )

        ax.set_xlabel('Recency (scaled)')
        ax.set_ylabel('Frequency (scaled)')
        ax.set_zlabel('Monetary (scaled)')
        ax.set_title('3D Cluster Visualization')
        ax.legend()

        show_chart_with_ai(
            fig_3d,
            "3D RFM Cluster Visualization",
            labels=rfm['Cluster'].astype(str).tolist(),
            values=rfm['Cluster'].tolist(),
            key="rfm_3d"
        )

        import textwrap

        st.markdown(textwrap.dedent("""
        <div style="background-color:#1e1e2e; border-left:5px solid #7c3aed; border-radius:8px; padding:20px 24px; margin-bottom:12px;">
            <h3 style="color:#a78bfa; margin:0 0 8px 0;">🏷️ Cluster 0: 🏆 Champions</h3>
            <p style="color:#e2e8f0; font-size:15px; line-height:1.7; margin:0;">
                Highly engaged customers with recent purchases and consistent spending.<br>
                They form the core revenue base.<br>
                <strong style="color:#a78bfa;">Strategy:</strong> Retain with loyalty rewards and early access offers.
            </p>
        </div>

        <div style="background-color:#1e1e2e; border-left:5px solid #7c3aed; border-radius:8px; padding:20px 24px; margin-bottom:12px;">
            <h3 style="color:#a78bfa; margin:0 0 8px 0;">🏷️ Cluster 1: 💤 Hibernating Customers</h3>
            <p style="color:#e2e8f0; font-size:15px; line-height:1.7; margin:0;">
                Customers who haven't purchased in a long time and have low engagement.<br>
                They are at risk of being permanently lost.<br>
                <strong style="color:#a78bfa;">Strategy:</strong> Reactivation campaigns and personalized discounts can help bring them back.
            </p>
        </div>

        <div style="background-color:#1e1e2e; border-left:5px solid #7c3aed; border-radius:8px; padding:20px 24px; margin-bottom:12px;">
            <h3 style="color:#a78bfa; margin:0 0 8px 0;">🏷️ Cluster 2: 💰 Big Spenders</h3>
            <p style="color:#e2e8f0; font-size:15px; line-height:1.7; margin:0;">
                High-frequency shoppers with strong monetary value.<br>
                These are premium customers who are highly responsive.<br>
                <strong style="color:#a78bfa;">Strategy:</strong> Exclusive collections and VIP programs.
            </p>
        </div>

        <div style="background-color:#1e1e2e; border-left:5px solid #7c3aed; border-radius:8px; padding:20px 24px; margin-bottom:12px;">
            <h3 style="color:#a78bfa; margin:0 0 8px 0;">🏷️ Cluster 3: 👑 Premium Loyalists</h3>
            <p style="color:#e2e8f0; font-size:15px; line-height:1.7; margin:0;">
                Extremely valuable customers with very high purchase frequency and spending.<br>
                They are your most elite and loyal segment.<br>
                <strong style="color:#a78bfa;">Strategy:</strong> Treat as elite members with concierge experiences and premium perks.
            </p>
        </div>
        """), unsafe_allow_html=True)

        # Chart — Cluster Distribution (Pie Chart)  
        fig_pie = plt.figure(figsize=(6, 6))

        cluster_counts = rfm['Cluster'].value_counts().sort_index()

        plt.pie(
            cluster_counts,
            labels=[f'Cluster {i}' for i in range(4)],
            autopct='%1.1f%%',
            colors=colors[:4],
            startangle=90
        )

        plt.title('Customer Distribution Across Clusters')
        show_chart_with_ai(
            fig_pie,
            "Customer Distribution Across Clusters",
            labels=[f"Cluster {i}" for i in range(4)],
            values=cluster_counts.tolist(),
            key="rfm_pie"
        )


        # fig_recency, ax = plt.subplots(figsize=(5, 5))
        # rfm.boxplot(column='Recency', by='Cluster', ax=ax)
        # ax.set_title('Recency Distribution by Cluster', fontweight='bold')
        # ax.set_xlabel('Cluster')
        # ax.set_ylabel('Recency')
        # plt.suptitle('')  # remove default title
        # plt.tight_layout()
        # show_chart_with_ai(
        #     fig_recency,
        #     "Recency by Cluster",
        #     [],
        #     [],
        #     key="recency_box"
        # )

        # fig_frequency, ax = plt.subplots(figsize=(5, 5))
        # rfm.boxplot(column='Frequency', by='Cluster', ax=ax)
        # ax.set_title('Frequency Distribution by Cluster', fontweight='bold')
        # ax.set_xlabel('Cluster')
        # ax.set_ylabel('Frequency')
        # plt.suptitle('')  # remove pandas default title
        # plt.tight_layout()
        # show_chart_with_ai(
        #     fig_frequency,
        #     "Frequency by Cluster",
        #     [],
        #     [],
        #     key="frequency_box"
        # )

        # fig_monetary, ax = plt.subplots(figsize=(5, 5))
        # rfm.boxplot(column='Monetary', by='Cluster', ax=ax)
        # ax.set_title('Monetary Distribution by Cluster', fontweight='bold')
        # ax.set_xlabel('Cluster')
        # ax.set_ylabel('Monetary')
        # plt.suptitle('')  # remove pandas auto-title
        # plt.tight_layout()
        # show_chart_with_ai(
        #     fig_monetary,
        #     "Monetary by Cluster",
        #     [],
        #     [],
        #     key="monetary_box"
        # )

        

        # Ensure date column exists
        if 'InvoiceDate' in df.columns:
            df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
            df['YearMonth'] = df['InvoiceDate'].dt.to_period('M').astype(str)
            df['DayOfWeek'] = df['InvoiceDate'].dt.day_name()
            df['Date'] = df['InvoiceDate'].dt.date
            df['Month'] = df['InvoiceDate'].dt.month
            df['Year'] = df['InvoiceDate'].dt.year
        else:
            st.error("InvoiceDate column not found in dataset")

        # Now safe to group
        monthly_sales = df.groupby('YearMonth').agg({
            'Monetary': 'sum'
        }).reset_index()

        # Monthly sales trend
        monthly_sales = df.groupby('YearMonth').agg({
            'InvoiceID': 'nunique',
            'Quantity': 'sum',
            'TotalAmount': 'sum',
            'CustomerID': 'nunique'
        }).reset_index()
        monthly_sales.columns = ['YearMonth', 'Transactions', 'Quantity', 'Revenue', 'Customers']
        monthly_sales['YearMonth'] = monthly_sales['YearMonth'].astype(str)


        # fig_rev, ax = plt.subplots(figsize=(6, 4))
        # ax.plot(range(len(monthly_sales)), monthly_sales['Revenue'], marker='o', linewidth=2)
        # ax.set_xlabel('Month')
        # ax.set_ylabel('Revenue (£ Thousands)')
        # ax.set_title('Monthly Revenue Trend')
        # # Format y-axis to show values in thousands
        # from matplotlib.ticker import FuncFormatter
        # ax.yaxis.set_major_formatter(FuncFormatter(lambda x, p: f'£{x/1000:.0f}K'))
        # ax.grid(True, alpha=0.3)
        # ax.set_xticks(range(0, len(monthly_sales), 3))
        # ax.set_xticklabels(monthly_sales['YearMonth'].iloc[::3], rotation=45)
        # show_chart_with_ai(
        #     fig_rev,
        #     "Monthly Revenue Trend",
        #     monthly_sales['YearMonth'].tolist(),
        #     monthly_sales['Revenue'].tolist(),
        #     key="sales_rev_trend"
        # )

        fig_txn, ax = plt.subplots(figsize=(6, 4))
        ax.bar(range(len(monthly_sales)), monthly_sales['Transactions'])
        ax.set_xlabel('Month')
        ax.set_ylabel('Number of Transactions')
        ax.set_title('Monthly Transaction Volume')
        ax.grid(True, axis='y', alpha=0.3)
        ax.set_xticks(range(0, len(monthly_sales), 3))
        ax.set_xticklabels(monthly_sales['YearMonth'].iloc[::3], rotation=45)
        show_chart_with_ai(
            fig_txn,
            "Monthly Transaction Volume",
            monthly_sales['YearMonth'].tolist(),
            monthly_sales['Transactions'].tolist(),
            key="sales_txn_trend"
        )

        dow_sales = df.groupby('DayOfWeek')['TotalAmount'].sum().reindex(
            ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
        )
        fig_dow, ax = plt.subplots(figsize=(6, 4))
        ax.bar(dow_sales.index, dow_sales.values)
        ax.set_xlabel('Day of Week')
        ax.set_ylabel('Revenue (£ Thousands)')
        ax.set_title('Sales by Day of Week')
        from matplotlib.ticker import FuncFormatter
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x, p: f'£{x/1000:.0f}K'))
        ax.tick_params(axis='x', rotation=45)
        ax.grid(True, axis='y', alpha=0.3)
        show_chart_with_ai(
            fig_dow,
            "Sales by Day of Week",
            dow_sales.index.tolist(),
            dow_sales.values.tolist(),
            key="sales_dow"
        )

        # monthly_pattern = df.groupby('Month')['TotalAmount'].sum()
        # months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
        # fig_season, ax = plt.subplots(figsize=(6, 4))
        # ax.plot(monthly_pattern.index, monthly_pattern.values, marker='o', linewidth=2)
        # ax.set_xlabel('Month')
        # ax.set_ylabel('Revenue (£ Thousands)')
        # ax.set_title('Seasonal Pattern')
        # from matplotlib.ticker import FuncFormatter
        # ax.yaxis.set_major_formatter(FuncFormatter(lambda x, p: f'£{x/1000:.0f}K'))
        # ax.set_xticks(range(1, 13))
        # ax.set_xticklabels(months, rotation=45)
        # ax.grid(True, alpha=0.3)
        # show_chart_with_ai(
        #     fig_season,
        #     "Seasonal Revenue Pattern",
        #     months,
        #     monthly_pattern.values.tolist(),
        #     key="sales_seasonality"
        # )




        # ====================================================================================
        # SECTION 5: PRODUCT PERFORMANCE ANALYSIS (SAFE VERSION)
        # ====================================================================================

        required_cols = [
            'ProductName', 'Quantity', 'TotalAmount',
            'CustomerID', 'UnitPrice', 'InvoiceID'
        ]

        missing_cols = [col for col in required_cols if col not in df.columns]

        if missing_cols:
            st.error(f"Missing columns for Product Performance Analysis: {missing_cols}")
        else:

            st.subheader("📦 Product Performance Analysis")

            product_stats = df.groupby('ProductName').agg({
                'Quantity': ['sum', 'mean', 'count'],
                'TotalAmount': 'sum',
                'CustomerID': 'nunique',
                'UnitPrice': 'first'
            }).reset_index()
            product_stats.columns = [
                'ProductName', 'Total_Quantity', 'Avg_Quantity',
                'Transactions', 'Revenue', 'Unique_Customers', 'Price'
            ]
            product_stats = product_stats.sort_values('Revenue', ascending=False)
            product_stats['Avg_Transaction_Value'] = product_stats['Revenue'] / product_stats['Transactions']


            top_products_revenue = product_stats.head(15)
            fig_rev, ax = plt.subplots(figsize=(7, 5))
            ax.barh(
                range(len(top_products_revenue)),
                top_products_revenue['Revenue'],
                color='#2E86AB',
                alpha=0.8
            )
            ax.set_yticks(range(len(top_products_revenue)))
            ax.set_yticklabels(top_products_revenue['ProductName'], fontsize=9)
            ax.set_xlabel('Revenue (£ Thousands)', fontsize=11)
            ax.set_title('Top 15 Products by Revenue', fontsize=12, fontweight='bold')
            ax.grid(True, alpha=0.3, axis='x')
            show_chart_with_ai(
                fig_rev,
                "Top Products by Revenue",
                top_products_revenue['ProductName'].tolist(),
                top_products_revenue['Revenue'].tolist(),
                key="exact_top_revenue"
            )

            top_products_qty = product_stats.nlargest(15, 'Total_Quantity')
            fig_qty, ax = plt.subplots(figsize=(7, 5))
            ax.barh(
                range(len(top_products_qty)),
                top_products_qty['Total_Quantity'],
                color='#F18F01',
                alpha=0.8
            )
            ax.set_yticks(range(len(top_products_qty)))
            ax.set_yticklabels(top_products_qty['ProductName'], fontsize=9)
            ax.set_xlabel('Quantity Sold', fontsize=11)
            ax.set_title('Top 15 Products by Quantity', fontsize=12, fontweight='bold')
            ax.grid(True, alpha=0.3, axis='x')
            show_chart_with_ai(
                fig_qty,
                "Top Products by Quantity",
                top_products_qty['ProductName'].tolist(),
                top_products_qty['Total_Quantity'].tolist(),
                key="exact_top_quantity"
            )

            # fig_scatter, ax = plt.subplots(figsize=(7, 5))
            # scatter = ax.scatter(
            #     product_stats['Total_Quantity'],
            #     product_stats['Revenue'],
            #     s=product_stats['Transactions'] * 2,
            #     alpha=0.6,
            #     c=product_stats['Unique_Customers'],
            #     cmap='viridis'
            # )
            # ax.set_xlabel('Total Quantity Sold', fontsize=11)
            # ax.set_ylabel('Revenue (£ Thousands)', fontsize=11)
            # ax.set_title(
            #     'Product Performance Matrix (Size=Transactions, Color=Customers)',
            #     fontsize=12,
            #     fontweight='bold'
            # )
            # ax.grid(True, alpha=0.3)
            # plt.colorbar(scatter, ax=ax, label='Unique Customers')
            # show_chart_with_ai(
            #     fig_scatter,
            #     "Product Performance Matrix",
            #     product_stats['Total_Quantity'].astype(str).tolist(),
            #     product_stats['Revenue'].tolist(),
            #     key="exact_product_matrix"
            # )


            # profit_products = product_stats.nlargest(15, 'Avg_Transaction_Value')
            # fig_profit, ax = plt.subplots(figsize=(7, 5))
            # ax.barh(
            #     range(len(profit_products)),
            #     profit_products['Avg_Transaction_Value'],
            #     color='#A23B72',
            #     alpha=0.8
            # )
            # ax.set_yticks(range(len(profit_products)))
            # ax.set_yticklabels(profit_products['ProductName'], fontsize=9)
            # ax.set_xlabel('Average Transaction Value (£)', fontsize=11)
            # ax.set_title(
            #     'Top 15 Products by Average Transaction Value',
            #     fontsize=12,
            #     fontweight='bold'
            # )
            # ax.grid(True, alpha=0.3, axis='x')
            # show_chart_with_ai(
            #     fig_profit,
            #     "Most Profitable Products",
            #     profit_products['ProductName'].tolist(),
            #     profit_products['Avg_Transaction_Value'].tolist(),
            #     key="exact_profit_products"
            # )

            # st.markdown("### 📊 Product Insights")
            # st.write(f"Total Unique Products: {len(product_stats)}")
            # st.write(f"Top Product Revenue: £{product_stats.iloc[0]['Revenue']:,.2f}")
            # st.write(f"Average Product Revenue: £{product_stats['Revenue'].mean():,.2f}")
            # st.write(f"Median Product Revenue: £{product_stats['Revenue'].median():,.2f}")



        # ====================================================================================
        # SECTION 6: GEOGRAPHIC ANALYSIS
        # ====================================================================================

        # country_stats = df.groupby('Country').agg({
        #     'InvoiceID': 'nunique',
        #     'Quantity': 'sum',
        #     'TotalAmount': 'sum',
        #     'CustomerID': 'nunique',
        #     'UnitPrice': 'mean'   
        # }).reset_index()
        # country_stats.columns = [
        #     'Country', 'Transactions', 'Quantity',
        #     'Revenue', 'Unique_Customers', 'Avg_Price'
        # ]
        # country_stats['Avg_Customer_Value'] = (
        #     country_stats['Revenue'] / country_stats['Unique_Customers']
        # )
        # country_stats['Avg_Transaction_Value'] = (
        #     country_stats['Revenue'] / country_stats['Transactions']
        # )
        # country_stats = country_stats.sort_values('Revenue', ascending=False)


        # top_countries_plot = country_stats.head(20)
        # colors_revenue = plt.cm.RdYlGn(
        #     np.linspace(0.3, 0.9, len(top_countries_plot))
        # )
        # fig_geo_rev, ax = plt.subplots(figsize=(6, 4))
        # ax.barh(
        #     range(len(top_countries_plot)),
        #     top_countries_plot['Revenue'],
        #     color=colors_revenue
        # )
        # ax.set_yticks(range(len(top_countries_plot)))
        # ax.set_yticklabels(top_countries_plot['Country'], fontsize=9)
        # ax.set_xlabel('Revenue (£ Thousands)')
        # ax.set_title('Top 20 Countries by Revenue', fontweight='bold')
        # ax.grid(True, alpha=0.3, axis='x')
        # show_chart_with_ai(
        #     fig_geo_rev,
        #     "Top Countries by Revenue",
        #     top_countries_plot['Country'].tolist(),
        #     top_countries_plot['Revenue'].tolist(),
        #     key="geo_top_revenue"
        # )

        # top_countries_cust = country_stats.head(15)
        # fig_geo_cust, ax = plt.subplots(figsize=(6, 4))
        # ax.bar(
        #     range(len(top_countries_cust)),
        #     top_countries_cust['Unique_Customers'],
        #     color='#4ECDC4',
        #     alpha=0.8
        # )
        # ax.set_xticks(range(len(top_countries_cust)))
        # ax.set_xticklabels(
        #     top_countries_cust['Country'],
        #     rotation=45,
        #     ha='right'
        # )
        # ax.set_ylabel('Number of Customers')
        # ax.set_title('Top 15 Countries by Customer Count', fontweight='bold')
        # ax.grid(True, alpha=0.3, axis='y')
        # show_chart_with_ai(
        #     fig_geo_cust,
        #     "Customer Count by Country",
        #     top_countries_cust['Country'].tolist(),
        #     top_countries_cust['Unique_Customers'].tolist(),
        #     key="geo_customer_count"
        # )

        # high_value_countries = country_stats.nlargest(15, 'Avg_Customer_Value')
        # fig_geo_value, ax = plt.subplots(figsize=(6, 4))
        # ax.barh(
        #     range(len(high_value_countries)),
        #     high_value_countries['Avg_Customer_Value'],
        #     color='#F18F01',
        #     alpha=0.8
        # )
        # ax.set_yticks(range(len(high_value_countries)))
        # ax.set_yticklabels(high_value_countries['Country'], fontsize=9)
        # ax.set_xlabel('Average Customer Value (£)')
        # ax.set_title('Top 15 Countries by Avg Customer Value', fontweight='bold')
        # ax.grid(True, alpha=0.3, axis='x')
        # show_chart_with_ai(
        #     fig_geo_value,
        #     "High Value Countries",
        #     high_value_countries['Country'].tolist(),
        #     high_value_countries['Avg_Customer_Value'].tolist(),
        #     key="geo_high_value"
        # )

        # fig_geo_scatter, ax = plt.subplots(figsize=(6, 4))
        # scatter = ax.scatter(
        #     country_stats['Unique_Customers'],
        #     country_stats['Revenue'],
        #     s=country_stats['Transactions'] / 2,
        #     alpha=0.6,
        #     c=country_stats['Avg_Customer_Value'],
        #     cmap='plasma'
        # )
        # ax.set_xlabel('Customer Count')
        # ax.set_ylabel('Revenue (£ Thousands)')
        # ax.set_title(
        #     'Market Size vs Revenue (Size=Transactions, Color=Value)',
        #     fontweight='bold'
        # )
        # ax.grid(True, alpha=0.3)
        # # annotate top 5 countries
        # for _, row in country_stats.head(5).iterrows():
        #     ax.annotate(
        #         row['Country'],
        #         (row['Unique_Customers'], row['Revenue']),
        #         fontsize=8
        #     )
        # plt.colorbar(scatter, ax=ax, label='Avg Customer Value (£)')
        # show_chart_with_ai(
        #     fig_geo_scatter,
        #     "Market Penetration Matrix",
        #     country_stats['Country'].head(10).tolist(),
        #     country_stats['Revenue'].head(10).tolist(),
        #     key="geo_market_matrix"
        # )




