# Text-only demo version

import streamlit as st
import requests
import asyncio
import websockets
import json
import nest_asyncio
import time

nest_asyncio.apply()

###############################################################################
# 1) GLOBAL CONFIG
###############################################################################
MODEL_ID = "gpt-4o-realtime-preview-2024-12-17"
REALTIME_ENDPOINT = "wss://api.openai.com/v1/realtime"

# Retrieve the API key from HF secrets
OPENAI_API_KEY = st.secrets["OPENAI_API_KEY"]  # Must be set in Space "Secrets"

st.set_page_config(page_title="DiplomAI Realtime (Text-Only)", layout="centered")
st.title("DiplomAI (Text-Only Realtime)")

# Debug: show partial key to confirm it's loaded
st.write(f"**Debug**: Key prefix: {OPENAI_API_KEY[:5]}... (len={len(OPENAI_API_KEY)})")

# Session state for ephemeral session, conversation, etc.
if "session_id" not in st.session_state:
    st.session_state["session_id"] = None
if "ephemeral_key" not in st.session_state:
    st.session_state["ephemeral_key"] = None
if "conversation" not in st.session_state:
    st.session_state["conversation"] = []

###############################################################################
# 2) CREATE EPHEMERAL SESSION (TEXT-ONLY)
###############################################################################
def create_ephemeral_session(
    model=MODEL_ID,
    instructions="You are a helpful assistant for conflict resolution."
):
    """
    Creates a TEXT-ONLY Realtime session (no audio).
    """
    url = "https://api.openai.com/v1/realtime/sessions"
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }
    body = {
        "model": model,
        "instructions": instructions,
        "modalities": ["text"]  # <-- TEXT ONLY
    }
    resp = requests.post(url, headers=headers, json=body)
    resp.raise_for_status()
    data = resp.json()
    ephemeral_key = data["client_secret"]["value"]
    session_id = data["id"]
    return session_id, ephemeral_key

###############################################################################
# 3) Async Function to Send One User Message, Get One Assistant Reply
###############################################################################
async def send_user_message(ephemeral_key, user_text):
    extra_headers = [
        ("Authorization", f"Bearer {ephemeral_key}"),
        ("Content-Type", "application/json"),
        ("openai-beta", "realtime=v1")
    ]
    async with websockets.connect(
        REALTIME_ENDPOINT + f"?model={MODEL_ID}",
        extra_headers=extra_headers
    ) as websocket:
        
        # 1) read initial event
        initial_event = await websocket.recv()
        st.write("**Raw Event** (initial):", initial_event)
        
        # 2) create user message
        msg_id = f"msg_{int(time.time())}"
        create_event = {
            "type": "conversation.item.create",
            "item": {
                "id": msg_id,
                "type": "message",
                "role": "user",
                "content": [
                    {"type": "input_text", "text": user_text}
                ]
            }
        }
        await websocket.send(json.dumps(create_event))
        
        # read any server feedback for that event
        # not strictly necessary, but let's log everything
        # the server might respond with an echo "conversation.item.created" for the user message
        # then a separate "conversation.item.created" for the assistant
        while True:
            try:
                response_str = await websocket.recv()
                st.write("**Raw Event**:", response_str)
                data = json.loads(response_str)
                
                # If an assistant message is created, return it
                if data.get("type") == "conversation.item.created":
                    item = data.get("item", {})
                    if item.get("role") == "assistant":
                        # gather text
                        assistant_reply = ""
                        for c in item.get("content", []):
                            if c.get("type") == "output_text":
                                assistant_reply += c["text"]
                        return assistant_reply
            
            except websockets.ConnectionClosedOK:
                # connection closed normally
                return ""
            except Exception as e:
                st.error(f"WebSocket error: {e}")
                return ""

###############################################################################
# 4) STREAMLIT UI: Session + Chat
###############################################################################
col1, col2 = st.columns([1,1])
with col1:
    if st.button("Create New Session"):
        try:
            sess_id, eph_key = create_ephemeral_session()
            st.session_state["session_id"] = sess_id
            st.session_state["ephemeral_key"] = eph_key
            st.session_state["conversation"] = []
            st.session_state["conversation"].append({
                "role": "system",
                "text": f"Session created: {sess_id}"
            })
        except Exception as e:
            st.error(f"Failed to create session: {e}")

with col2:
    if st.button("Clear Chat"):
        st.session_state["conversation"] = []

if st.session_state["session_id"]:
    st.write(f"**Current Session**: {st.session_state['session_id']}")
    # Show the "Session created: sess_xxx"
    for msg in st.session_state["conversation"]:
        if msg["role"] == "system":
            st.info(msg["text"])
        elif msg["role"] == "user":
            st.markdown(f"**You:** {msg['text']}")
        elif msg["role"] == "assistant":
            st.markdown(f"**Assistant:** {msg['text']}")
else:
    st.info("No session created yet. Click 'Create New Session' to begin.")

if st.session_state["ephemeral_key"]:
    user_input = st.text_input("Enter your message here:")
    if st.button("Send Message"):
        if user_input.strip():
            # Store user message in local conversation
            st.session_state["conversation"].append({
                "role": "user",
                "text": user_input
            })
            # Send to Realtime
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            assistant_resp = loop.run_until_complete(
                send_user_message(st.session_state["ephemeral_key"], user_input)
            )
            if assistant_resp:
                st.session_state["conversation"].append({
                    "role": "assistant",
                    "text": assistant_resp
                })
            else:
                st.warning("No assistant response received (check logs).")
        else:
            st.warning("Please enter a message before sending.")
else:
    st.write("No ephemeral session key. Please create a new session first.")
