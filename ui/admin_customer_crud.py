import streamlit as st
from services.grocery_customer_service import (
    create_grocery_customer,
    delete_grocery_customer
)

def grocery_crud_ui():
    st.subheader("Admin - Grocery Customers")

    tab1, tab2 = st.tabs(["Add", "Delete"])

    with tab1:
        cust_id = st.text_input("Customer ID")
        income = st.number_input("Income")

        if st.button("Add Customer"):
            create_grocery_customer({
                "_id": cust_id,
                "Income": income,
                "Year_Birth": 1990
            })
            st.success("Customer added")

    with tab2:
        cust_id = st.text_input("Delete Customer ID")

        if st.button("Delete"):
            delete_grocery_customer(cust_id)
            st.success("Deleted")