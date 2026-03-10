import streamlit as st

# Import dataset predictors
from core.predictors.grocery_predictor import grocery_prediction_ui
from core.predictors.cloth_predictor import cloth_prediction_ui
# from core.predictors.shoes_predictor import shoes_prediction_ui


def prediction_page():
    st.title("🤖 Customer Segmentation")

    dataset = st.selectbox(
        "Select Dataset",
        ["Grocery", "Cloth"]
    )

    # -------------------------
    # Route based on dataset
    # -------------------------
    if dataset == "Grocery":
        grocery_prediction_ui()

    elif dataset == "Cloth":
        cloth_prediction_ui()
