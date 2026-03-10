import streamlit as st
import pandas as pd
import joblib
from sklearn.preprocessing import StandardScaler
import io
# from core.predictors.grocery_predictor import interpret_cluster
from utils.rfm_story import generate_rfm_story
from core.groq_insights import get_chart_insights_from_data
from services.grocery_customer_service import get_cloth_transactions
from datetime import timedelta
from services.grocery_customer_service import get_all_cloth_transactions

# Load once (cached for performance)
@st.cache_resource
def load_models():
    kmeans = joblib.load("models/cloth/model.pkl")
    scaler = joblib.load("models/cloth/scaler.pkl")
    return kmeans, scaler

def interpret_cloth_cluster(cluster_id: int):
    clusters = {
        0: {
            "name": "🏆 Champions",
            "summary": (
                "Highly engaged customers with recent purchases and consistent spending. "
                "They form the core revenue base. Retain with loyalty rewards and early access offers."
            )
        },
        1: {
            "name": "💤 Hibernating Customers",
            "summary": (
                "Customers who haven’t purchased in a long time and have low engagement. "
                "Reactivation campaigns and personalized discounts can help bring them back."
            )
        },
        2: {
            "name": "💰 Big Spenders",
            "summary": (
                "High-frequency shoppers with strong monetary value. "
                "These are premium customers who respond well to exclusive collections and VIP programs."
            )
        },
        3: {
            "name": "👑 Premium Loyalists",
            "summary": (
                "Extremely valuable customers with very high purchase frequency and spending. "
                "Treat as elite members with concierge experiences and premium perks."
            )
        }
    }

    return clusters.get(cluster_id, {
        "name": "Unknown Segment",
        "summary": "No interpretation available."
    })

def cloth_prediction_ui():
    kmeans, scaler = load_models()
    st.subheader("👗 Cloth Customer Segmentation")

    mode = st.radio("Select Input & Prediction Mode", ["Fetch & Predict by Customer ID", "Manual Entry", "Bulk Upload", "Fetch From Database"])



    if mode == "Fetch & Predict by Customer ID":
        cust_id = st.number_input("Enter Customer ID", 0, 1000000, 17850)

        if st.button("Fetch & Predict"):
            txns = get_cloth_transactions(cust_id)

            if not txns:
                st.error("No transactions found for this customer")
                return
            
            df = pd.DataFrame(txns)
            df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
            df["TotalAmount"] = df["Quantity"] * df["UnitPrice"]

            ref_date = df["InvoiceDate"].max() + timedelta(days=1)

            rfm = df.groupby("CustomerID").agg({
                "InvoiceDate": lambda x: (ref_date - x.max()).days,
                "InvoiceID": "count",
                "TotalAmount": "sum"
            }).reset_index()

            rfm.columns = ["CustomerID","Recency","Frequency","Monetary"]

            st.markdown("### Fetched RFM Values")
            st.dataframe(rfm[rfm["CustomerID"] == cust_id])

            X = rfm[["Recency","Frequency","Monetary"]]
            X_scaled = scaler.transform(X)

            cluster = kmeans.predict(X_scaled)[0]
    
            result = interpret_cloth_cluster(cluster)
            st.success(f"Predicted Segment: Cluster {cluster}")
            st.markdown(f"### 🏷 Segment Name: {result['name']}")
            st.info(result["summary"])

    elif mode == "Manual Entry":
        st.markdown("### Manual Prediction")
        recency = st.number_input("Recency (days)", 0, 1000, 1)
        frequency = st.number_input("Frequency (purchases)", 0, 10000, 297)
        monetary = st.number_input("Monetary Value ($)", 0, 1000000, 5391)

        input_df = pd.DataFrame({
            'Recency': [recency],
            'Frequency': [frequency],
            'Monetary': [monetary]
        })

        if st.button("Predict Segment"):
            scaled = scaler.transform(input_df)
            cluster = kmeans.predict(scaled)
            cluster_id = cluster[0]

            result = interpret_cloth_cluster(cluster_id)
            st.success(f"Predicted Segment: Cluster {cluster_id}")
            st.markdown(f"### 🏷 Segment Name: {result['name']}")
            st.info(result["summary"])

    elif mode == "Bulk Upload":
        # -------------------------
        # CSV Upload Prediction
        # -------------------------
        st.markdown("### 📂 Bulk Prediction (Upload CSV)")
        uploaded_file = st.file_uploader("Upload Cloth Excel File", type=["xlsx","xls","excel"])

        if uploaded_file:
            df = pd.read_excel(uploaded_file, engine='openpyxl')

            # =============================
            # Cleaning
            # =============================
            df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'], yearfirst=True)

            df.rename(columns={
                'InvoiceNo': 'InvoiceID',
                'Description': 'ProductName'
            }, inplace=True)

            df.dropna(inplace=True)
            df = df[df['Quantity'] > 0].copy()

            # =============================
            # Feature Engineering
            # =============================
            df['TotalAmount'] = df['Quantity'] * df['UnitPrice']

            reference_date = df['InvoiceDate'].max() + pd.Timedelta(days=1)

            # RFM Calculation
            rfm = df.groupby('CustomerID').agg({
                'InvoiceDate': lambda x: (reference_date - x.max()).days,  # Recency
                'InvoiceID': 'count',                                      # Frequency
                'TotalAmount': 'sum'                                       # Monetary
            }).reset_index()

            rfm.columns = ['CustomerID', 'Recency', 'Frequency', 'Monetary']

            """ Predict segments for uploaded data"""
            features = ['Recency', 'Frequency', 'Monetary']
            X = rfm[features]
            X_scaled = scaler.transform(X)
            rfm['Cluster'] = kmeans.predict(X_scaled)

            """ Merge predictions back to original dataframe for display"""
            df = df.merge(rfm, on='CustomerID', how='left')

            st.session_state["analytics_data"] = df
            st.session_state["dataset_type"] = "cloth"

            st.success("Segmentation Complete")
            st.divider()
            st.markdown("### 📊 Segmentation Results on rfm dataset")
            st.dataframe(rfm.head())
            st.divider()
            st.markdown("### 📊 Segmentation Results on original dataset")
            st.dataframe(df.head())
            

            output = io.BytesIO()
            rfm.to_excel(output, index=False, engine='openpyxl')
            excel_data =   output.getvalue()
            st.download_button(
                "Download Results",
                excel_data,
                "cloth_segmented.xlsx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

            st.divider()
            st.markdown("RFM Cluster Stories")
            stories = generate_rfm_story(rfm)

            st.subheader("🧠 AI RFM Storytelling")

            for cluster, story in stories.items():
                st.markdown(f"### Cluster {cluster}")
                st.markdown(story)

            if st.button("🤖 Generate AI RFM Summary"):
                combined_story = "\n".join(stories.values())
                ai_summary = get_chart_insights_from_data(
                    "RFM Customer Segments",
                    list(stories.keys()),
                    list(stories.values())
                )
                st.success(ai_summary)

    elif mode == "Fetch From Database":

        st.markdown("### ☁ Fetch Transactions From MongoDB Atlas")

        if st.button("Fetch Data & Run Segmentation"):

            data = get_all_cloth_transactions()

            if not data:
                st.error("No data found in MongoDB")
                return

            df = pd.DataFrame(data)

            st.success(f"Fetched {len(df)} transactions from MongoDB")

            # -----------------------------
            # Cleaning
            # -----------------------------
            df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
            df = df[df["Quantity"] > 0]

            df["TotalAmount"] = df["Quantity"] * df["UnitPrice"]

            reference_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)

            # -----------------------------
            # RFM Calculation
            # -----------------------------
            rfm = df.groupby("CustomerID").agg({
                "InvoiceDate": lambda x: (reference_date - x.max()).days,
                "InvoiceID": "count",
                "TotalAmount": "sum"
            }).reset_index()

            rfm.columns = ["CustomerID","Recency","Frequency","Monetary"]

            # -----------------------------
            # Clustering
            # -----------------------------
            features = ["Recency","Frequency","Monetary"]

            X = rfm[features]
            X_scaled = scaler.transform(X)

            rfm["Cluster"] = kmeans.predict(X_scaled)

            # Merge back
            df = df.merge(rfm, on="CustomerID", how="left")

            # Save for analytics page
            st.session_state["analytics_data"] = df
            st.session_state["dataset_type"] = "cloth"

            st.success("Segmentation Complete")

            st.markdown("### RFM Table")
            st.dataframe(rfm.head())

            st.markdown("### Dataset Preview")
            st.dataframe(df.head())

            st.info("Now go to Analytics Page to visualize results 📊")
        



    
    # -------------------------
    # Manual Prediction
    # -------------------------
    # st.markdown("### Manual Prediction")
    # rececncy = st.number_input("Recency (days)", 0, 30)
    # frequency = st.number_input("Frequency (purchases)", 0, 100)
    # monetary = st.number_input("Monetary Value ($)", 0, 10000)
    # input_df = pd.DataFrame({
    #     'Recency': [rececncy],
    #     'Frequency': [frequency],
    #     'Monetary': [monetary]
    # })
    # if st.button("Predict Segment"):
    #     scaled = scaler.transform(input_df)
    #     cluster = kmeans.predict(scaled)
    #     st.success(f"Predicted Segment: Cluster {cluster[0]}")
    # st.divider()



    # cust_id = st.number_input("Enter Customer ID", min_value=1)

    # if st.button("Fetch & Predict"):
    #     txns = get_cloth_transactions(cust_id)

    #     if not txns:
    #         st.error("No transactions found")
    #         return
        
    #     df = pd.DataFrame(txns)
    #     df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    #     df["TotalAmount"] = df["Quantity"] * df["UnitPrice"]

    #     ref_date = df["InvoiceDate"].max() + timedelta(days=1)

    #     rfm = df.groupby("CustomerID").agg({
    #         "InvoiceDate": lambda x: (ref_date - x.max()).days,
    #         "InvoiceID": "count",
    #         "TotalAmount": "sum"
    #     }).reset_index()

    #     rfm.columns = ["CustomerID","Recency","Frequency","Monetary"]

    #     # Here i want to fill the RFM values of fetched customer into the manual input fields for better user experience
    #     st.markdown("### Fetched RFM Values")
    #     st.dataframe(rfm[rfm["CustomerID"] == cust_id])

    #     X = rfm[["Recency","Frequency","Monetary"]]
    #     X_scaled = scaler.transform(X)

    #     cluster = kmeans.predict(X_scaled)[0]
    #     st.success(f"Customer Segment: {cluster}")
    