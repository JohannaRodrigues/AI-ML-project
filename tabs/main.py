import streamlit as st
import importlib

st.set_page_config(page_title="My Multi-Page App", layout="wide")

# Initialize session state for navigation
if "page" not in st.session_state:
    st.session_state["page"] = "home"

# Function to switch pages
def switch_page(page):
    if st.session_state["page"] != page:
        st.session_state["page"] = page
        st.rerun()  # Forces Streamlit to refresh and clear previous content

# Sidebar Navigation
if st.sidebar.button("Home"):
    switch_page("home")
if st.sidebar.button("InfoHub"):
    switch_page("stock_info_dashboard")
if st.sidebar.button("Prediction Zone"):
    switch_page("stock_prediction_dashboard")
if st.sidebar.button("News QnA"):
    switch_page("news_qna")
if st.sidebar.button("Technicals"):
    switch_page("technical_indicators")

# Clear previous content
st.empty()

# Dynamically import and execute the selected page
try:
    
    page_module = importlib.import_module(f"tabs.{st.session_state['page']}")
    print(f"Trying to load: tabs.{st.session_state['page']}")  # Debug print
    page_module.show()  # Call the function from the module

except ModuleNotFoundError:

    st.error("Page not found!")
    
# import importlib

# try:
#     module = importlib.import_module("tabs.news_qna")
#     print("Module loaded successfully!")
#     module.show()
# except ModuleNotFoundError as e:
#     print(f"Error: {e}")
