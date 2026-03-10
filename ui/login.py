
import streamlit as st
from core.auth import login_user, create_user
from core.mongo import get_db

def login_page():
    st.title("🔐 SegAI Login")

    db = get_db()
    users_col = db.users

    # Check if any users exist
    user_count = users_col.count_documents({})

    # 🟢 FIRST TIME SETUP
    if user_count == 0:
        st.warning("No users found. Create first admin account.")

        username = st.text_input("Admin Username")
        password = st.text_input("Admin Password", type="password")

        if st.button("Create Admin Account"):
            create_user(username, password, "admin")
            st.success("Admin created! Please login.")
            st.rerun()
        return

    # 🔐 NORMAL LOGIN
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        user = login_user(username, password)
        if user:
            st.session_state.user = user
            st.success("Login successful")
            st.rerun()
        else:
            st.error("Invalid credentials")

    









# import streamlit as st
# from core.auth import login_user

# def login_page():
#     st.title("🔐 SegAI Login")

#     username = st.text_input("Username")
#     password = st.text_input("Password", type="password")

#     if st.button("Login"):
#         user = login_user(username, password)
#         if user:
#             st.session_state.user = user
#             st.success("Login successful")
#             st.rerun()
#         else:
#             st.error("Invalid credentials")