import streamlit as st
import requests
import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

# Configure Streamlit page layout
st.set_page_config(page_title="Mectro Support Portal", page_icon="🤖", layout="centered")

# Initialize session state variables if they don't exist
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "customer_name" not in st.session_state:
    st.session_state.customer_name = ""

from db_utils import get_db_connection  # Import our central connector utility

def verify_login(username, password):
    """Checks the database to verify customer credentials cleanly."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        query = "SELECT customer_name FROM users WHERE username = %s AND password = %s;"
        cursor.execute(query, (username, password))
        result = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        if result:
            return True, result[0]
        return False, ""
    except Exception as e:
        st.error(f"Database connection error: {e}")
        return False, ""

# ----------------- SCREEN 1: LOGIN INTERFACE -----------------
if not st.session_state.logged_in:
    st.title("🔒 Mectro Customer Portal Login")
    st.write("Please sign in to access AI Customer Support.")
    
    username = st.text_input("Username / Email", placeholder="e.g., varun@mectro.com")
    password = st.text_input("Password", type="password", placeholder="Enter your password")
    
    if st.button("Login", use_container_width=True):
        is_valid, name = verify_login(username, password)
        if is_valid:
            st.session_state.logged_in = True
            st.session_state.customer_name = name
            st.success(f"Welcome back, {name}!")
            st.rerun()
        else:
            st.error("Invalid Username or Password. Please try again.")

# ----------------- SCREEN 2: CHAT HUB INTERFACE -----------------
else:
    st.title(f"🤖 Mectro AI Support Hub")
    st.subheader(f"Hello, {st.session_state.customer_name}! How can we help you today?")
    
    # Logout button in the sidebar
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.customer_name = ""
        st.rerun()

    # Form to submit problem details
    with st.form("support_form", clear_on_submit=False):
        user_query = st.text_area("Describe the issue or query you are experiencing:", 
                                  placeholder="Type your question here (e.g., Can I get a refund for my item?)...")
        submitted = st.form_submit_button("Submit to AI Agents")
        
    if submitted:
        if not user_query.strip():
            st.warning("Please enter a valid problem or query description before submitting.")
        else:
            with st.spinner("Agents are analyzing your request and checking records..."):
                try:
                    # Communicate with our FastAPI running backend
                    backend_url = "http://127.0.0.1:8000/support/ask"
                    payload = {"query": user_query}
                    
                    response = requests.post(backend_url, json=payload)
                    
                    if response.status_code == 200:
                        data = response.json()
                        
                        st.markdown("---")
                        st.subheader("📋 System Actions & Assessment")
                        # Display what the backend agent found internally
                        st.info(f"**Identified Intent Category:** {data.get('detected_intent')}")
                        
                        st.subheader("💬 Official Customer Resolution")
                        st.write(data.get("final_response"))
                    else:
                        st.error(f"Backend returned an error code: {response.status_code}")
                except Exception as e:
                    st.error(f"Could not connect to the backend API server. Make sure FastAPI is running! Error: {e}")