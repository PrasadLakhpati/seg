# import streamlit as st

# def sidebar():
    # role = st.session_state.user["role"]

    # st.sidebar.title("SegAI Menu")

    # if role == "admin":
    #     return st.sidebar.radio("Go to", ["Predict", "Analytics", "Admin"])

    # if role == "analyst":
    #     return st.sidebar.radio("Go to", ["Predict", "Analytics"])

    # return st.sidebar.radio("Go to", ["Predict"])


    

import streamlit as st
from utils.session import logout

def sidebar():
    st.sidebar.title("🚀 SegAI Platform")

    user = st.session_state.get("user")


    if isinstance(user, dict):
        name = user.get("username") or user.get("email") or "User"
        role = user.get("role", "viewer")

        st.sidebar.markdown(f"👤 **{name}**")
        st.sidebar.markdown(f"Role: `{role}`")
    
   
    # -----------------------------
    # Role-based Navigation
    # -----------------------------
    
    pages = ["Predict"]  # everyone can predict

    if user:
        role = user.get("role")

        if role in ["admin", "analyst"]:
            pages.append("Analytics")

        if role == "admin":
            pages.append("Admin")

    # Navigation menu
    page = st.sidebar.radio("📌 Navigation", pages)

    st.sidebar.divider()

    # -----------------------------
    # Logout button
    # -----------------------------
    if st.sidebar.button("🚪 Logout", use_container_width=True):
        logout()

    return page