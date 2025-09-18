#region IMPORTS
import base64
import csv
import json
import os
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

import requests
import streamlit as st
from st_audiorec import st_audiorec  # pip install st_audiorec
from streamlit_extras.stylable_container import stylable_container
#endregion

from gtts import gTTS
import tempfile

#region CONSTANTS
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8080") 
APP_NAME = os.getenv("APP_NAME", "capital_agent")  # Make sure this is the right URL for your API

NEO_LOGO_PATH = "./assets/neo_logo.svg"
COMPANY_LOGO_PATH = "./assets/capgemini_logo.svg"

USERS_FILE_PATH = "./sample_data/combined.txt"
#endregion

#region FUNCTIONS
def img_to_data_uri(path: str) -> str:
    """
    Converts an image file to a data URI string for embedding in HTML.
    Supports SVG and common image formats. 
    Returns a string suitable for use as an image src attribute.
    """
    ext = Path(path).suffix.lower().lstrip(".")
    mime = "image/svg+xml" if ext == "svg" else f"image/{ext}"
    data = base64.b64encode(open(path, "rb").read()).decode()
    return f"data:{mime};base64,{data}"


def load_users_from_file(path: str) -> dict[str, str]:
    """
    Loads users from a CSV file into a dictionary.
    The file should have 'user_id,user_name' format.
    Returns a dictionary mapping user names to user IDs.
    """
    users = {}
    try:
        with open(path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            for row in reader:
                if len(row) == 2:
                    user_id, user_name = row
                    users[user_name.strip()] = user_id.strip()
    except FileNotFoundError:
        st.error(f"Users file not found at {path}")
    return users


def user_logoff() -> None:
    """
    Logs out the current user by clearing user-related session state variables and reruns the app.
    """
    st.session_state.user_name = ""
    st.session_state.user_id = ""
    st.session_state.messages = []
    st.rerun()


def is_button_enabled() -> bool:
    """
    Returns True if no user is logged in, used to disable buttons when appropriate.
    """
    return st.session_state.user_name == ''


def create_session():
    """
    Create a new session with the capital agent.
    """
    session_id = f"session-{int(time.time())}"

    try:
        response = requests.post(
            f"{API_BASE_URL}/apps/{APP_NAME}/users/{st.session_state.user_id}/sessions/{session_id}",
            headers={"Content-Type": "application/json"},
            data='{"user_id": "' + st.session_state.user_id + '"}',
            timeout=10
        )
        response.raise_for_status()

        st.session_state.session_id = session_id
        st.session_state["messages"] = [{"role": "assistant", "content": "How can I help you?"}]
        return True
    except requests.exceptions.RequestException as e:
        st.error(f"Failed to create session: {e}")
        return False


def send_message(text_message: str = "", audio_bytes: Optional[bytes] = None):
    """
    Send a message (text or audio) to the capital agent and process the response.
    """
    if not st.session_state.session_id:
        if not create_session():
            return "Failed to start a session. Please try again."

    # Build message parts
    parts = []
    if text_message:
        parts.append({"text": text_message})
    if audio_bytes:
        # The backend expects base64 encoded audio
        encoded_audio = base64.b64encode(audio_bytes).decode()
        # Assuming WAV format from st_audiorec, which is the default
        parts.append({"inline_data": {"mime_type": "audio/wav", "data": encoded_audio}})

    if not parts:
        st.warning("Attempted to send an empty message.")
        return "Please provide a message to send."
        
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
                    "parts": parts
                }
            }),
            timeout=120  # Increased timeout for potentially large audio files or long processing times
        )
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        st.error(f"Error sending message: {e}")
        return f"Sorry, I couldn't get a response. API Error: {e}"

    # Process the response
    events = response.json()

    assistant_message = ""
    for event in reversed(events):
        content = event.get("content", {})
        if content.get("role") == "model" and content.get("parts"):
            if content["parts"] and "text" in content["parts"][0]:
                assistant_message = content["parts"][0]["text"]
                break  # Found the message, no need to continue loop

    if not assistant_message:
        return "Received an empty or non-text response from the assistant."
    return assistant_message


def get_user_sessions(user_id : str):
    """
    Get all sessions for a user.
    """
    try:
        response = requests.get(
            f"{API_BASE_URL}/apps/{APP_NAME}/users/{user_id}/sessions",
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        response.raise_for_status()
        sessions_list = []
        sessions = response.json()
        for session in sessions:
            last_update_time = datetime.fromtimestamp(session["lastUpdateTime"]).strftime('%d/%m/%Y - %H:%M')
            sessions_list.append({'id': session['id'], 'name' : last_update_time}) 
        sessions_list = sorted(sessions_list,key=lambda x : x["name"], reverse=True)
        return sessions_list
    except requests.exceptions.RequestException as e:
        st.error(f"Failed to get sessions: {e}")
        return []


def get_chat_history(sessions : list[dict]) -> tuple[list[str], list[str]]:
    """
    Returns two lists for the chat history sidebar: session names (for display) and session IDs (for internal use).
    Only the first 8 sessions are included.
    """
    options = []
    labels = []
    for session in sessions[:8]:
        options.append(session["name"])
        labels.append(session["id"])

    return options,labels


def get_session_history(user_id: str, session_id: str) -> list[dict]:
    """
    Get message history for a given session.
    NOTE: The API endpoint GET /.../sessions/{session_id} is expected to return a
    session object which contains the message history under the "events" key.
    """
    try:
        response = requests.get(
            f"{API_BASE_URL}/apps/{APP_NAME}/users/{user_id}/sessions/{session_id}",
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        response.raise_for_status()
        response_data = response.json()

        # The history is under the "events" key in the session object.
        history_events = response_data.get("events", [])

        messages = []
        if not history_events:
            # For a new or empty session, show the initial prompt.
            return [{"role": "assistant", "content": "How can I help you?"}]

        for event in history_events:
            content = event.get("content", {})
            role = content.get("role")
            parts = content.get("parts")

            # We only care about text messages from user or model to display in chat.
            if role in ("user", "model") and parts and isinstance(parts, list) and len(parts) > 0 and "text" in parts[0]:
                display_role = "assistant" if role == "model" else role
                messages.append({"role": display_role, "content": parts[0]["text"]})
        
        if not messages:
            return [{"role": "assistant", "content": "How can I help you?"}]

        return messages

    except requests.exceptions.RequestException as e:
        st.error(f"Failed to load chat history: {e}")
        return [{"role": "assistant", "content": "Failed to load chat history. Please start a new chat."}]
#endregion

#region SESION_STATE VARIABLES
if "users" not in st.session_state:
    st.session_state.users = load_users_from_file(USERS_FILE_PATH)

if "user_id" not in st.session_state:
    st.session_state.user_id = ""

if "user_name" not in st.session_state:
    st.session_state.user_name = ""

if "session_id" not in st.session_state:
    st.session_state.session_id = ""

if "messages" not in st.session_state:
    st.session_state["messages"] = [{"role": "assistant", "content": "How can I help you?"}]

if "chat_captions" not in st.session_state:
    st.session_state.chat_captions  = []

if "chat_names" not in st.session_state:
    st.session_state.chat_names  = []
#endregion

# Set page config
st.set_page_config(
    page_title="NEO",
    page_icon="assets/favicon.ico",
    layout="wide"
)

@st.dialog("Log In to Your Account", width="medium")
def user_login_dialog():
    """
    Displays a dialog for user login, allowing the user to select a profile and log in.
    Updates session state with the selected user and reruns the app.
    """
    option = st.selectbox(
        "Please select your user profile:",
        st.session_state.users)
    if st.button("OK"):
        st.session_state.user_name = option
        st.session_state.user_id = st.session_state.users[option]
        st.rerun()

#region TOP BAR
st.markdown(f"""
<style>
    :root {{ --topbar-h: 64px; }}

    /* --- Topbar fija, sin márgenes, pegada al top --- */
    .topbar {{
        position: fixed; top: 0; left: 0; width: 100%;
        z-index: 1000;
        background: #F5F5F5; color: var(--text-color);
        height: var(--topbar-h);
        display: grid; grid-template-columns: 1fr auto 1fr;
        align-items: center;
        padding: 0 .75rem; margin: 0;
    }}

    /* Centro: logo */
    .topbar .center img {{ height: 32px; display: block; }}

    /* Derecha: usuario */
    .topbar .right {{ justify-self: end; display: inline-flex; align-items: center; gap: .5rem; font-weight: 600; }}
                
    .topbar .avatar {{
        width: 28px; height: 28px; border-radius: 50%; display: grid; place-items: center;
        background: #EEF1F5; color: #334155; font-size: 14px; border: 1px solid rgba(49,51,63,.1);
    }}
</style>""",unsafe_allow_html=True)

st.markdown(f"""<div class="topbar">
        <div></div>
        <div class="center">
                <img src="{img_to_data_uri(NEO_LOGO_PATH)}" alt="logo"></div>
        <div class="right">
            <img src="{img_to_data_uri(COMPANY_LOGO_PATH)}" alt="logo"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)
 #endregion           

#region SIDEBAR
with st.sidebar:   
    # 1. User
    if not st.session_state["user_name"]:
        col1,col2 = st.columns([0.6,0.4],vertical_alignment="center")
        col1.html("<p><small>You're not logged in. Please sign in to continue.</small></p>")
        if col2.button("Sign In"):
            user_login_dialog()
    else:
        col1,col2,col3 = st.columns([0.2,0.6,0.2],vertical_alignment="center")
        col1.image("assets/user.png",width="content")
        col2.text(st.session_state.user_name)
        if col3.button("X"):
            user_logoff()

    # 2. New chat
    with stylable_container(
        key="blue_button",
        css_styles="""
            div.stButton > button {
                padding: 0;
                border: none;
                border-radius: 10px; /* ajusta si tu botón tiene más/menos radio */
                background-color: #0070AD;
                color: #FFFFFF;
            }
            div.stButton > button:hover {
                background-color: #12ABDB;
            }
            div.stButton > button:active {
                transform: translateY(1px);
            }
            """,
        ):
            if st.button("\\+ New Chat", width="stretch", disabled=is_button_enabled()):
                if create_session():
                    st.rerun()
    
    st.write("---") # Spacer

    # 3. Chat History
    # This code block manages the display and selection of chat history in the sidebar.
    st.markdown("### Chat History")

    if st.session_state.user_id:
        st.session_state.chat_names, st.session_state.chat_captions = get_chat_history(get_user_sessions(st.session_state.user_id))

        try:
            current_chat_index = st.session_state.chat_captions.index(st.session_state.session_id) if st.session_state.session_id else 0
        except (ValueError, IndexError):
            current_chat_index = 0

        if len(st.session_state.chat_names) > 0:
            selected_chat_name = st.radio(
                label='Chat History',
                label_visibility="collapsed",
                options=st.session_state.chat_names,
                captions=st.session_state.chat_captions,
                index=current_chat_index,
                key="chat_history_selector",
                disabled=is_button_enabled()
            )

            # When a chat is selected, it loads the corresponding session's messages and updates 
            # the session state, triggering a rerun to refresh the UI.
            if selected_chat_name and st.session_state.chat_names:
                selected_chat_index = st.session_state.chat_names.index(selected_chat_name)
                selected_session_id = st.session_state.chat_captions[selected_chat_index]

                if st.session_state.session_id != selected_session_id:
                    st.session_state.session_id = selected_session_id
                    st.session_state.messages = get_session_history(st.session_state.user_id, selected_session_id)
                    st.rerun()
        else:
            st.html('<span style="font-size:85%">No chat history available</span>.')
    else:
        st.html('<span style="font-size:85%">No chat history available</span>.')

    st.write("---") # Spacer
    # Elements at the bottom of the sidebar 
    st.markdown("🛍️ **NEO Marketplace**")
    st.markdown("❓ **FAQ**")
    st.markdown("⬆️ **Updates**")
    st.markdown("⚙️ **Settings**")
#endregion

st.info('NEO may display inaccurate information. Always validate responses independently.', icon='ℹ️')
audio_bytes = None
if st.session_state.user_name:
    audio_bytes = st_audiorec()

# 1. Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if "audio" in msg and msg.get("audio"):
            st.audio(msg["audio"])
        if "content" in msg and msg.get("content"):
            st.write(msg["content"])

prompt = st.chat_input("What can I help you with?", accept_file=False, disabled=is_button_enabled())

if audio_bytes:
    # User has just recorded audio.
    st.session_state.messages.append({"role": "user", "audio": audio_bytes})
    st.chat_message("user").audio(audio_bytes)
    with st.spinner("Processing audio..."):
        msg = send_message(audio_bytes=audio_bytes)
    st.session_state.messages.append({"role": "assistant", "content": msg})
    st.chat_message("assistant").write(msg)

    # Text-to-Speech for assistant's response
    if msg:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_audio:
            tts = gTTS(msg, lang="en")
            tts.save(temp_audio.name)
            st.audio(temp_audio.name, format="audio/mp3")
            os.unlink(temp_audio.name)  # Clean up the temporary file

elif prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)
    with st.spinner("Thinking..."):
        msg = send_message(text_message=prompt)
    st.session_state.messages.append({"role": "assistant", "content": msg})
    st.chat_message("assistant").write(msg)

    # Text-to-Speech for assistant's response
    if msg:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_audio:
            tts = gTTS(msg, lang="en")
            tts.save(temp_audio.name)
            temp_audio_path = temp_audio.name  # Save the path before closing the file

        # Play the audio file
        st.audio(temp_audio_path, format="audio/mp3")

        # Delete the file after playback
        os.unlink(temp_audio_path)