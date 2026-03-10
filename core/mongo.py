
from pymongo import MongoClient
import streamlit as st

@st.cache_resource
def get_db():
    client = MongoClient(st.secrets["MONGO_URI"])
    return client[st.secrets["DB_NAME"]]

# mongoDB username : prasadlakhpati102_db_user
# mongoDB password : rPEdnB8PTrCmGuxH