"""
Capital Agent Chat Application
================================

This Streamlit application provides a chat interface for interacting with the ADK Capital Agent.
It allows users to create sessions, send messages, and receive text responses.

Requirements:
------------
- ADK API Server running (e.g., on localhost:8080).
- Capital Agent registered and available in the ADK
- Streamlit and requests packages installed

Usage:
------
1. Start the ADK API Server: `adk api_server --env .env --port 8080`
2. Run this Streamlit app: `streamlit run apps/capital_agent.py`
3. Click "Create Session" in the sidebar.
4. Start chatting with the Capital Agent.

Architecture:
------------
- Session Management: Creates and manages ADK sessions for stateful conversations
- Message Handling: Sends user messages to the ADK API and processes text responses

API Assumptions:
--------------
1. ADK API Server runs on localhost:8080.
2. Capital Agent is registered with app_name="capital_agent"
3. Responses follow the ADK event structure with model outputs.

"""
import streamlit as st
import requests
import json
import uuid
import time
import os

# Set page config
st.set_page_config(
    page_title="Capital Agent Chat",
    page_icon="🌍",
    layout="wide"
)

# Constants
API_BASE_URL = os.environ.get("API_BASE_URL", "http://localhost:8080")
APP_NAME = "capital_agent"  # Ensure this matches your agent's app_name

# Initialize session state variables
if "user_id" not in st.session_state:
    st.session_state.user_id = f"user-{uuid.uuid4()}"

if "session_id" not in st.session_state:
    st.session_state.session_id = None

if "messages" not in st.session_state:
    st.session_state.messages = []

def create_session():
    """
    Create a new session with the capital agent.

    This function:
    1. Generates a unique session ID
    2. Sends a POST request to the ADK API to create a session
    3. Updates the session state variables if successful

    Returns:
        bool: True if session was created successfully, False otherwise

    API Endpoint:
        POST /apps/{app_name}/users/{user_id}/sessions/{session_id}
    """
    session_id = f"session-{int(time.time())}"
    try:
        response = requests.post(
            f"{API_BASE_URL}/apps/{APP_NAME}/users/{st.session_state.user_id}/sessions/{session_id}",
            headers={"Content-Type": "application/json"},
            data=json.dumps({}),
            timeout=10
        )
        response.raise_for_status()  # Raise an exception for bad status codes

        st.session_state.session_id = session_id
        st.session_state.messages = []
        return True
    except requests.exceptions.RequestException as e:
        st.error(f"Failed to create session: {e}")
        return False

def send_message(message):
    """
    Send a message to the capital agent and process the response.

    This function:
    1. Adds the user message to the chat history
    2. Sends the message to the ADK API
    3. Processes the response to extract the final text response
    4. Updates the chat history with the assistant's response

    Args:
        message (str): The user's message to send to the agent

    Returns:
        bool: True if message was sent and processed successfully, False otherwise

    API Endpoint:
        POST /run
    """
    if not st.session_state.session_id:
        st.error("No active session. Please create a session first.")
        return False

    # Add user message to chat
    st.session_state.messages.append({"role": "user", "content": message})

    # Send message to API
    try:
        response = requests.post(
            f"{API_BASE_URL}/run",
            headers={"Content-Type": "application/json"},
            data=json.dumps({
                "app_name": APP_NAME,
                "user_id": st.session_state.user_id,
                "session_id": st.session_state.session_id,
                "new_message": {
                    "role": "user",
                    "parts": [{"text": message}]
                }
            }),
            timeout=30  # Longer timeout for potentially slow API calls
        )
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        st.error(f"Error sending message: {e}")
        # Also add an error message to the chat
        st.session_state.messages.append({"role": "assistant", "content": f"API Error: {e}"})
        return False

    # Process the response
    events = response.json()

    # Extract assistant's text response
    assistant_message = "Sorry, I couldn't get a response."  # Default message

    for event in reversed(events):  # Look from the end for the final model response
        content = event.get("content", {})
        if content.get("role") == "model" and content.get("parts"):
            if "text" in content["parts"][0]:
                assistant_message = content["parts"][0]["text"]
                break  # Found the last model text response

    # Add assistant response to chat
    st.session_state.messages.append({"role": "assistant", "content": assistant_message})

    return True

# UI Components
st.title("🌍 Capital City Agent")
st.subheader("Your friendly AI assistant for world capitals, powered by Google ADK.")


# Sidebar for session management
with st.sidebar:
    st.header("Session Management")

    if st.session_state.session_id:
        st.success(f"Active session: {st.session_state.session_id}")
        if st.button("➕ New Session"):
            if create_session():
                st.rerun()
    else:
        st.warning("No active session")
        if st.button("➕ Create Session"):
            if create_session():
                st.rerun()

    st.divider()
    st.info(f"This app interacts with the '{APP_NAME}' via the ADK API Server at `{API_BASE_URL}`.")

# Chat interface

# Display messages
if st.session_state.session_id:
    for msg in st.session_state.messages:
        avatar = "🧑‍💻" if msg["role"] == "user" else "🌍"
        with st.chat_message(msg["role"], avatar=avatar):
            st.write(msg["content"])
else:
    st.info("👈 Create a session to start chatting")

# Input for new messages
if st.session_state.session_id:  # Only show input if session exists
    user_input = st.chat_input("Ask about a country's capital...")
    if user_input:
        send_message(user_input)
        st.rerun()  # Rerun to update the UI with new messages