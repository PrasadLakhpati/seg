import streamlit as st
from ui.login import login_page
from ui.sidebar import sidebar
from ui.prediction import prediction_page
from ui.analytics import analytics_page
from ui.admin import admin_panel

st.set_page_config(page_title="SegAI Platform", layout="wide")

# Not logged in
if "user" not in st.session_state:
    login_page()
    st.stop()

# Sidebar navigation
page = sidebar()

if page == "Predict":
    prediction_page()

elif page == "Analytics":
    analytics_page()

elif page == "Admin":
    admin_panel()