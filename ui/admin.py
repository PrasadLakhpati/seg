from datetime import datetime

import streamlit as st
import pandas as pd
from core.auth import create_user
from services.grocery_customer_service import (
    create_customer,
    get_customers,
    update_customer,
    delete_customer,
    get_customer_by_id
)
from services.cloth_customer_service import (
    create_cloth_customer,
    update_cloth_customer,
    delete_cloth_customer,
    get_cloth_customer_by_id
)



def admin_panel():
    st.header("Admin Panel")

    st.subheader("Create New User")

    username = st.text_input("New Username")
    password = st.text_input("New Password", type="password")
    role = st.selectbox("Role", ["admin", "analyst", "user"])

    if st.button("Create User"):
        create_user(username, password, role)
        st.success("User created successfully")

    st.title("🛠 Admin Panel — Customer Management")

    dataset = st.selectbox("Select Dataset", ["grocery", "cloth"])

    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 View", "➕ Create", "✏️ Update", "🗑 Delete"
    ])

    # =====================================
    # VIEW CUSTOMERS
    # =====================================
    with tab1:
        st.subheader("Customers")

        customers = get_customers(dataset)

        if customers:
            df = pd.DataFrame(customers)
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No customers found")

    # =====================================
    # CREATE CUSTOMER
    # =====================================
    with tab2:
        st.subheader("Create Customer")

        if dataset == "grocery":
            st.markdown("### Grocery Customer")
            col1, col2 = st.columns(2)

            with col1:
                id = st.number_input("Customer ID", min_value=1)
                year_birth = st.number_input("Year of Birth", 1900, 2025)
                num_store_purchases = st.number_input("Num Store Purchases", 0, 1000)
                dt_customer = st.date_input("Customer Since")
                recency = st.number_input("Recency (days)", 0, 365)

            with col2:
                mnt_wines = st.number_input("Wines ₹", 0, 10000)
                mnt_fruits = st.number_input("Fruits ₹", 0, 10000)
                mnt_meat_products = st.number_input("Meat Products ₹", 0, 10000)
                mnt_fish_products = st.number_input("Fish Products ₹", 0, 10000)
                mnt_sweet_products = st.number_input("Sweet Products ₹", 0, 10000)
                mnt_gold_prods = st.number_input("Gold Prods ₹", 0, 10000)
                

            if st.button("Create Grocery Customer"):

                # find current year to calculate age
                current_year = pd.Timestamp.now().year
                age = current_year - year_birth

                total_spending = (
                    mnt_wines + mnt_fruits + mnt_meat_products + mnt_fish_products + mnt_sweet_products + mnt_gold_prods
                )

                data = {
                    "ID": id,
                    "Year_Birth": year_birth,
                    "Education": "Unknown",
                    "Marital_Status": "Unknown",
                    "Income": 0,
                    "Kidhome": 0,
                    "Teenhome": 0,
                    "Dt_Customer": datetime.combine(dt_customer,datetime.min.time()),
                    "Recency": recency,
                    "MntWines": mnt_wines,
                    "MntFruits": mnt_fruits,
                    "MntMeatProducts": mnt_meat_products,
                    "MntFishProducts": mnt_fish_products,
                    "MntSweetProducts": mnt_sweet_products,
                    "MntGoldProds": mnt_gold_prods,
                    "NumDealsPurchases": 0,
                    "NumWebPurchases": 0,
                    "NumCatalogPurchases": 0,
                    "NumStorePurchases": num_store_purchases,
                    "NumWebVisitsMonth": 0,
                    "AcceptedCmp3": 0,
                    "AcceptedCmp4": 0,
                    "AcceptedCmp5": 0,
                    "AcceptedCmp1": 0,
                    "AcceptedCmp2": 0,
                    "Complain": 0,
                    "Response": 0,
                    "Age": age,
                    "Total_Spending": total_spending
                }
                cid = create_customer(dataset, data)
                st.success(f"Grocery customer created: {cid}")

        elif dataset == "cloth":
            st.markdown("### CLOTH CUSTOMERS")

            customer_id = st.number_input("Customer ID", min_value=0)
            invoice_id = st.number_input("Invoice ID", min_value=0)
            invoice_date = st.date_input("Invoice Date")
            # here add dropdown of products from cloth dataset
            product_name = st.selectbox("Product Name", ["Shirt", "Pants", "Jacket", "Shoes"])
            quantity = st.number_input("Quantity", min_value=0)
            unit_price = st.number_input("Unit Price of Product", min_value=0)
            
            if st.button("Create Cloth Customer"):
                total_spending = (quantity * unit_price)

                data = {
                    "InvoiceID": invoice_id,
                    "ProductName": product_name,
                    "Quantity": quantity,
                    "UnitPrice": unit_price,
                    "InvoiceDate": datetime.combine(invoice_date, datetime.min.time()),
                    "CustomerID": customer_id,
                    "TotalSpending": total_spending
                }

                cid = create_cloth_customer(dataset, data)
                st.success(f"Cloth Customer Created: {cid}")
            




    # =====================================
    # UPDATE CUSTOMER
    # =====================================
    with tab3:
        st.subheader("Update Customer")


        if dataset == "grocery":
            update_id = st.number_input("CustomerID to update",min_value=1, max_value=100000)

            if st.button("Load Customer"):
                if "edit_customer" in st.session_state:
                    del st.session_state["edit_customer"]
                
                customer = get_customer_by_id(dataset, update_id)
                if customer:
                    numeric_fields = [
                        "ID", "Year_Birth", "Recency", "NumStorePurchases",
                        "MntWines", "MntFruits", "MntMeatProducts",
                        "MntFishProducts", "MntSweetProducts", "MntGoldProds"
                    ]

                    for field in numeric_fields:
                        if field in customer and customer[field] is not None:
                            try:
                                customer[field] = int(customer[field])
                            except:
                                customer[field] = 0
    
                    st.session_state.edit_customer = customer
                    st.success("Customer loaded")
                else:
                    st.error("Not found")

                if "edit_customer" in st.session_state:
                    customer = st.session_state.get("edit_customer", {})
                    col1, col2 = st.columns(2)

                    with col1:
                        id = st.number_input(
                            "Customer ID",
                            min_value=1,
                            value=customer.get("ID"),
                            key="edit_id"
                        )

                        year_birth = st.number_input(
                            "Year of Birth",
                            1900, 2025,
                            value=customer.get("Year_Birth"),
                            key="edit_year_birth"
                        )

                        num_store_purchases = st.number_input(
                            "Num Store Purchases",
                            0, 1000,
                            value=customer.get("NumStorePurchases"),
                            key="edit_store"
                        )

                        # Handle datetime safely
                        dt_val = customer.get("Dt_Customer", datetime.now())
                        if isinstance(dt_val, str):
                            dt_val = datetime.fromisoformat(dt_val)

                        dt_customer = st.date_input(
                            "Customer Since",
                            value=dt_val,
                            key="edit_date"
                        )

                        recency = st.number_input(
                            "Recency (days)",
                            0, 365,
                            value=customer.get("Recency", 0),
                            key="edit_recency"
                        )

                    with col2:
                        mnt_wines = st.number_input("Wines ₹", 0, 10000, customer.get("MntWines", 0), key="edit_wines")
                        mnt_fruits = st.number_input("Fruits ₹", 0, 10000, customer.get("MntFruits", 0), key="edit_fruits")
                        mnt_meat_products = st.number_input("Meat Products ₹", 0, 10000, customer.get("MntMeatProducts", 0), key="edit_meat")
                        mnt_fish_products = st.number_input("Fish Products ₹", 0, 10000, customer.get("MntFishProducts", 0), key="edit_fish")
                        mnt_sweet_products = st.number_input("Sweet Products ₹", 0, 10000, customer.get("MntSweetProducts", 0), key="edit_sweet")
                        mnt_gold_prods = st.number_input("Gold Prods ₹", 0, 10000, customer.get("MntGoldProds", 0), key="edit_gold")

                    if st.button("Update Customer"):
                        current_year = pd.Timestamp.now().year
                        age = current_year - year_birth

                        total_spending = (
                            mnt_wines + mnt_fruits + mnt_meat_products +
                            mnt_fish_products + mnt_sweet_products + mnt_gold_prods
                        )

                        updated_data = {
                            "ID": id,
                            "Year_Birth": year_birth,
                            "Dt_Customer": datetime.combine(dt_customer, datetime.min.time()),
                            "Recency": recency,
                            "MntWines": mnt_wines,
                            "MntFruits": mnt_fruits,
                            "MntMeatProducts": mnt_meat_products,
                            "MntFishProducts": mnt_fish_products,
                            "MntSweetProducts": mnt_sweet_products,
                            "MntGoldProds": mnt_gold_prods,
                            "NumStorePurchases": num_store_purchases,
                            "Age": age,
                            "Total_Spending": total_spending
                        }

                        update_customer(dataset, id, updated_data)
                        st.success("Customer updated successfully ✅")

                        del st.session_state["edit_customer"]

        elif dataset == "cloth":
            update_id = st.number_input("CustomerID to update", min_value=0)     

            if st.button("Load Customer"):
                if "edit_cloth_customer" in st.session_state:
                    del st.session_state["edit_cloth_customer"]

                customer = get_cloth_customer_by_id(dataset, update_id)
                if customer:
                    numeric_fields = ["InvoiceID", "Quantity", "UnitPrice", "CustomerID"]

                    for field in numeric_fields:
                        if field in customer and customer[field] is not None:
                            try:
                                customer[field] = int(customer[field])
                            except:
                                customer[field] = 0

                    st.session_state.edit_cloth_customer = customer
                    st.success("Customer loaded")
                else:
                    st.error("Not found")

                if "edit_cloth_customer" in st.session_state:
                    customer = st.session_state.get("edit_cloth_customer", {})

                    invoice_id = st.number_input("Invoice ID", min_value=0, value=customer.get("InvoiceID", 0), key="edit_invoice")
                    quantity = st.number_input("Quantity", min_value=0, value=customer.get("Quantity", 0), key="edit_quantity")
                    unit_price = st.number_input("Unit Price of Product", min_value=0, value=customer.get("UnitPrice", 0), key="edit_unit_price")
                    invoice_date_val = customer.get("InvoiceDate", datetime.now())
                    if isinstance(invoice_date_val, str):
                        invoice_date_val = datetime.fromisoformat(invoice_date_val)

                    product_name = st.selectbox("Product Name", ["Shirt", "Pants", "Jacket", "Shoes"], index=0, key="edit_product_name")

                    invoice_date = st.date_input("Invoice Date", value=invoice_date_val, key="edit_invoice_date")
                    customer_id = st.number_input("Customer ID", min_value=0, value=customer.get("CustomerID", 0), key="edit_customer_id")

                    if st.button("Update Cloth Customer"):
                        total_spending = quantity * unit_price

                        updated_data = {
                            "InvoiceID": invoice_id,
                            "ProductName": product_name,
                            "Quantity": quantity,
                            "UnitPrice": unit_price,
                            "InvoiceDate": datetime.combine(invoice_date, datetime.min.time()),
                            "CustomerID": customer_id,
                            "TotalSpending": total_spending
                        }

                        update_cloth_customer(dataset, customer_id, updated_data)
                        st.success("Cloth Customer updated successfully ✅")

                        del st.session_state["edit_cloth_customer"] 

    # =====================================
    # DELETE CUSTOMER
    # =====================================
    with tab4:
        st.subheader("Delete Customer")

        if dataset == "grocery":
            delete_id = st.number_input("CustomerID to delete", min_value=0)

            if st.button("Delete"):
                delete_customer(dataset, delete_id)
                st.success("Deleted successfully")

        elif dataset == "cloth":
            delete_id = st.number_input("CustomerID to delete", min_value=0)

            if st.button("Delete"):
                delete_cloth_customer(dataset, delete_id)
                st.success("Deleted successfully")

