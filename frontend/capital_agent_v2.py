import streamlit as st
import requests
import json
import uuid
import time

# Set page config
st.set_page_config(
    page_title="NEO Capital Agent Chat",
    page_icon="./apps/favicon.ico",
    layout="wide"
)
# ---- Global styles (this goes after st.set_page_config) ----
st.markdown("""
<style>
.maxw { max-width: 1100px; margin: 0 auto; }

/* Shaded panel */
.shaded-panel {
  background: #eaf3ff;
  border: 1px solid #d6e6ff;
  padding: 10px 14px;
  border-radius: 8px;
  margin: 6px 0 14px;
  font-size: 0.9rem;
}

/* Divider line */
.hr-thin { margin: 6px 0 10px; }

/* More compact header */
.h1 {
  margin: 0;
  text-align: center;
  color: #0070ad;
  font-weight: 800;
  font-size: 1.8rem; /* a little bit smaller */
  line-height: 1.2;
}

/* Adjust the images so they don't add extra space */
.header-img img {
  display: block;
  margin: 0 auto;
  padding: 0;
}
</style>
""", unsafe_allow_html=True)


# Constants
API_BASE_URL = "http://localhost:8080"  # Make sure this is the right URL for your API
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
    """
    session_id = f"session-{int(time.time())}"
    try:
        response = requests.post(
            f"{API_BASE_URL}/apps/{APP_NAME}/users/{st.session_state.user_id}/sessions/{session_id}",
            headers={"Content-Type": "application/json"},
            data=json.dumps({}),
            timeout=10
        )
        response.raise_for_status()

        st.session_state.session_id = session_id
        st.session_state.messages = []
        return True
    except requests.exceptions.RequestException as e:
        st.error(f"Failed to create session: {e}")
        return False

def send_message(message):
    """
    Send a message to the capital agent and process the response.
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
            timeout=30
        )
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        st.error(f"Error sending message: {e}")
        st.session_state.messages.append({"role": "assistant", "content": f"API Error: {e}"})
        return False

    # Process the response
    events = response.json()

    # Extract assistant's text response
    assistant_message = "Sorry, I couldn't get a response."

    for event in reversed(events):
        content = event.get("content", {})
        if content.get("role") == "model" and content.get("parts"):
            if "text" in content["parts"][0]:
                assistant_message = content["parts"][0]["text"]
                break

    # Add assistant response to chat
    st.session_state.messages.append({"role": "assistant", "content": assistant_message})

    return True

# --- UI Components ---

# Hide Streamlit’s footer and menu
hide_st_style = """
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    </style>
    """
st.markdown(hide_st_style, unsafe_allow_html=True)

# ---- Sidebar ----
with st.sidebar:
    st.image("./apps/capgemini_logo.svg", width=150)
    st.write("---")

    # "New Chat" button that now manages the session logic
    if st.button("➕ New Chat", use_container_width=True):
        if create_session():
            st.rerun()

    st.write("### Recent Chats")
    # Display current session ID
    if st.session_state.session_id:
        st.markdown(f"- **{st.session_state.session_id.split('-')[-1]}** (Active)")
    else:
        st.markdown("- No active session")

    # You can add logic here to display a list of previous sessions if you store them.
    # For now, it's just a visual placeholder.

    for i in range(3): # Simulate some past chats
        st.markdown(f"- Chat {i+1}")

    st.write("---") # Spacer

    # Elements at the bottom of the sidebar
    st.markdown("⚙️ **Settings**")
    st.markdown("❓ **FAQ**")
    st.markdown("⬆️ **Updates**")
    st.markdown("🛍️ **NEO Marketplace**")


# ---- Main header ----
st.markdown('<div class="maxw">', unsafe_allow_html=True) # Centered container with maximum width
col_logo, col_neo_title, col_user_icon = st.columns([0.15, 0.7, 0.15], gap="large")
with col_logo:
    # Adjust the logo size if necessary to make it look good
    st.image("./apps/neo_logo.svg", use_container_width=True)
with col_neo_title:
    st.markdown("<h1 style='text-align: center; color: #0070ad;'>ADK AGENT  CHAT</h1>", unsafe_allow_html=True)
with col_user_icon:
    # User icon on the right; you can replace it with an image
    st.image("./apps/icons8-usuario-femenino-50.png", width=50)
    #st.markdown("<p style='text-align: right; font-size: 2em;'>👤</p>", unsafe_allow_html=True)


st.markdown("---") # Divider line below the header

# ---- Main content (chat area) ----

# Display messages
chat_container = st.container() # A container for the chat, to control scrolling if necessary

with chat_container:
    if st.session_state.session_id:
        for msg in st.session_state.messages:
            avatar = "🧑‍💻" if msg["role"] == "user" else "🌍" # Icons for user and assistant
            with st.chat_message(msg["role"], avatar=avatar):
                st.write(msg["content"])
    else:
        st.info("👈 Click on '➕ New Chat' to start a session and begin chatting.")


# ---- Chat input box ----
st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True) # Spacing before the input

user_input = st.chat_input("Ask NEO...")
if user_input:
    send_message(user_input)
    st.rerun()

st.markdown("<p style='text-align: right; font-size: 0.8em; color: gray;'>NEO may display inaccurate information. Always validate responses independently.</p>", unsafe_allow_html=True)