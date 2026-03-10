from unittest import result

import streamlit as st
import pandas as pd
import joblib
from services.grocery_customer_service import get_grocery_customer
from services.grocery_customer_service import get_all_grocery_customers

# Load once (cached for performance)
@st.cache_resource
def load_models():
    kmeans = joblib.load("models/grocery/model.pkl")
    scaler = joblib.load("models/grocery/scaler.pkl")
    return kmeans, scaler

def interpret_cluster(cluster):
    cluster_profiles = {
        0: {
            "name": "Budget Occasional Buyers",
            "summary": """
These customers spend relatively low amounts and purchase occasionally.
They are price-sensitive and respond well to discounts and bundle offers.
Strategy: Use promotional campaigns to increase basket size.
"""
        },
        1: {
            "name": "Mature Moderate Spenders",
            "summary": """
Older customers with steady moderate spending.
They are consistent but not highly engaged.
Strategy: Offer loyalty programs to improve retention.
"""
        },
        2: {
            "name": "High-Value Loyal Customers",
            "summary": """
Top spending customers with high purchase frequency.
They are your core revenue drivers.
Strategy: VIP treatment, exclusive offers, early access campaigns.
"""
        },
        3: {
            "name": "At-Risk Customers",
            "summary": """
Customers with moderate spending but high recency (haven't purchased recently).
They may churn if not re-engaged.
Strategy: Send win-back campaigns and personalized offers.
"""
        },
        4: {
            "name": "Premium Active Shoppers",
            "summary": """
High spending and highly active shoppers.
Very engaged and responsive.
Strategy: Upsell premium products and cross-sell.
"""
        },
        5: {
            "name": "Dormant High-Value Customers",
            "summary": """
Previously high-value customers who haven't purchased recently.
High risk of churn.
Strategy: Reactivation campaigns with strong incentives.
"""
        }
    }

    return cluster_profiles.get(cluster, {
        "name": "Unknown Segment",
        "summary": "No interpretation available."
    })

def grocery_prediction_ui():
    kmeans, scaler = load_models()

    st.subheader("🥦 Grocery Customer Prediction")

    mode = st.radio(
        "Select Input & Prediction Mode",
        ["Fetch & Predict by Customer ID", "Manual Entry", "Bulk Upload", "Fetch From Database"]
    )

    # -------------------------
    # FETCH FROM MONGODB
    # -------------------------
    if mode == "Fetch & Predict by Customer ID":
        cust_id = st.number_input("Enter Customer ID", min_value=5524)

        if st.button("Fetch & Predict"):
            customer = get_grocery_customer(cust_id)

            if not customer:
                st.error("Customer not found")
                return

            st.success("Customer loaded")

            df = pd.DataFrame([customer])

            # Feature engineering
            df["Age"] = 2026 - df["Year_Birth"]
            spend_cols = [
                'MntWines','MntFruits','MntMeatProducts',
                'MntFishProducts','MntSweetProducts','MntGoldProds'
            ]
            df["Total_Spending"] = df[spend_cols].sum(axis=1)

            # here when the customer is fetched, i want to fill its values into the manual editable input fields for better user experience
            st.markdown("### Fetched Customer Values")
            st.dataframe(df)

            # Update manual input fields with fetched values
            st.session_state["total_spending"] = df["Total_Spending"].iloc[0]
            st.session_state["num_store_purchases"] = df["NumStorePurchases"].iloc[0]
            st.session_state["recency"] = df["Recency"].iloc[0]

            st.number_input("Age", 18, 100, value=df["Age"].iloc[0], key="age")
            st.number_input("Total Spending", 0, value=df["Total_Spending"].iloc[0], key="total_spending")
            st.number_input("Store Purchases", 0, value=df["NumStorePurchases"].iloc[0], key="num_store_purchases")
            st.number_input("Recency (days)", 0, value=df["Recency"].iloc[0], key="recency")
            

            features = [
                'Age','Total_Spending','NumStorePurchases','Recency'
            ]

            X = df[features]
            X_scaled = scaler.transform(X)
            cluster = kmeans.predict(X_scaled)[0]

            result = interpret_cluster(cluster)

            st.success(f"Predicted Cluster: {cluster}")
            st.markdown(f"### 🏷 Segment Name: {result['name']}")
            st.info(result["summary"])

    # -------------------------
    # MANUAL ENTRY
    # -------------------------
    elif mode == "Manual Entry":
        st.markdown("### Manual Prediction")
        age = st.number_input("Age", 18, 100, 69)
        total_spending = st.number_input("Total Spending",0, 100000, 1528)
        num_store_purchases = st.number_input("Store Purchases", 0, 1000, 4)
        recency = st.number_input("Recency (days)", 0, 100, 58)

        input_df = pd.DataFrame({
            'Age': [age],
            'Total_Spending': [total_spending],
            'NumStorePurchases': [num_store_purchases],
            'Recency': [recency]
        })

        if st.button("Predict Segment"):
            scaled = scaler.transform(input_df)
            cluster = kmeans.predict(scaled)
            cluster_id = cluster[0]
            result = interpret_cluster(cluster_id)

            st.success(f"Predicted Segment: Cluster {cluster_id}")
            st.markdown(f"### 🏷 Segment Name: {result['name']}")
            st.info(result["summary"])


    # -------------------------
    # BULK UPLOAD
    # -------------------------
    elif mode == "Bulk Upload":
        st.subheader("🛒 Bulk Grocery Customer Segmentation")
    
        st.markdown("### 📂 Bulk Prediction (Upload CSV)")

        uploaded_file = st.file_uploader("Upload Grocery CSV", type="csv")

        if uploaded_file:
            df = pd.read_csv(uploaded_file)
            st.dataframe(df.head())

            # === Feature Engineering ===
            df['Dt_Customer'] = pd.to_datetime(df['Dt_Customer'], dayfirst=True)
            df['Age'] = 2026 - df['Year_Birth']

            spend_cols = [
                'MntWines', 'MntFruits', 'MntMeatProducts',
                'MntFishProducts', 'MntSweetProducts', 'MntGoldProds'
            ]
            df['Total_Spending'] = df[spend_cols].sum(axis=1)

            df.dropna(inplace=True)

            features = [
                'Age',
                'Total_Spending',
                'NumStorePurchases',
                'Recency'
            ]

            X = df[features]

            # Predict
            X_scaled = scaler.transform(X)
            df['Cluster'] = kmeans.predict(X_scaled)

            st.session_state["X_scaled"] = X_scaled
            st.session_state["analytics_data"] = df
            st.session_state["dataset_type"] = "grocery"

            st.success("Segmentation Complete")
            st.dataframe(df.head())

            st.bar_chart(df['Cluster'].value_counts())

            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                "Download Results",
                csv,
                "grocery_segmented.csv",
                "text/csv"
            )

    elif mode == "Fetch From Database":

        st.subheader("☁ Grocery Segmentation From MongoDB Atlas")

        if st.button("Fetch Data & Run Segmentation"):

            data = get_all_grocery_customers()

            if not data:
                st.error("No data found in MongoDB")
                return

            df = pd.DataFrame(data)

            st.success(f"Fetched {len(df)} customers from MongoDB")

            # ---------------------
            # Feature Engineering
            # ---------------------

            df["Age"] = 2026 - df["Year_Birth"]

            spend_cols = [
                'MntWines','MntFruits','MntMeatProducts',
                'MntFishProducts','MntSweetProducts','MntGoldProds'
            ]

            df["Total_Spending"] = df[spend_cols].sum(axis=1)

            df.dropna(inplace=True)

            features = [
                'Age',
                'Total_Spending',
                'NumStorePurchases',
                'Recency'
            ]

            X = df[features]

            # ---------------------
            # Scaling + Prediction
            # ---------------------

            X_scaled = scaler.transform(X)

            df["Cluster"] = kmeans.predict(X_scaled)

            # ---------------------
            # Store for Analytics Page
            # ---------------------

            st.session_state["X_scaled"] = X_scaled
            st.session_state["analytics_data"] = df
            st.session_state["dataset_type"] = "grocery"

            st.success("Segmentation Complete")

            st.markdown("### Dataset Preview")
            st.dataframe(df.head())

            st.bar_chart(df["Cluster"].value_counts())

            st.info("Go to the Analytics Page to visualize full insights 📊")