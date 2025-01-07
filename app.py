# Audio + Text Realtime input using OpenAI's Realtime API:

# ---[ 1. Uninstall and Reinstall websockets ]---
#!pip uninstall -y websockets
#!pip install websockets==10.4 nest_asyncio requests

import os
import requests
import nest_asyncio
nest_asyncio.apply()  # allows nested asyncio in Colab

import asyncio
import websockets
import json

print("Websockets version:", websockets.__version__)

# ---[ 2. Environment ]---
os.environ["OPENAI_API_KEY"] = "YOUR OPENAI API KEY"

REALTIME_ENDPOINT = "wss://api.openai.com/v1/realtime"
MODEL_ID = "gpt-4o-realtime-preview-2024-12-17"

def create_ephemeral_session(
    model=MODEL_ID,
    instructions="You are a helpful assistant for conflict resolution."
):
    """
    Calls the OpenAI Realtime REST endpoint to create a session,
    returning (session_id, ephemeral_key).
    """
    url = "https://api.openai.com/v1/realtime/sessions"
    headers = {
        "Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}",
        "Content-Type": "application/json"
    }
    body = {
        "model": model,
        "instructions": instructions,
        # We'll keep audio+text to show how to do it with a multi-modality session.
        "modalities": ["audio","text"]
    }
    resp = requests.post(url, headers=headers, json=body)
    resp.raise_for_status()
    data = resp.json()
    ephemeral_key = data["client_secret"]["value"]
    session_id = data["id"]
    return session_id, ephemeral_key

session_id, ephemeral_key = create_ephemeral_session()
print(f"Session created: {session_id}")
print(f"Ephemeral key: {ephemeral_key}")

async def realtime_text_chat(ephemeral_key):
    async with websockets.connect(
        REALTIME_ENDPOINT + f"?model={MODEL_ID}",
        extra_headers=[
            ("Authorization", f"Bearer {ephemeral_key}"),
            ("Content-Type", "application/json"),
            ("openai-beta", "realtime=v1")   # Required for Realtime
        ]
    ) as websocket:
        print("Connected to Realtime API over WebSocket.")

        # 1. Read the initial event (session.created, or any error)
        greeting = await websocket.recv()
        print("Initial event:", greeting)

        # 2. Create a user message (text)
        create_event = {
            "type": "conversation.item.create",
            "item": {
                "id": "msg_001",
                "type": "message",
                "role": "user",
                "content": [
                    {"type": "input_text", "text": "Hello, how are you?"}
                ]
            }
        }
        await websocket.send(json.dumps(create_event))
        print("Sent user message: 'Hello, how are you?'")

        # 3. Request an assistant response, referencing the parent_item_id
        request_response_event = {
            "type": "response.create",
            "item": {
                # 'id' can be any unique ID for the assistant's message
                "id": "resp_001",
                # 'parent_item_id' must match the user's message ID above
                "parent_item_id": "msg_001"
            }
        }
        await websocket.send(json.dumps(request_response_event))
        print("Requested assistant response for 'msg_001'")

        # 4. Read subsequent server events
        try:
            while True:
                response = await websocket.recv()
                data = json.loads(response)
                print("\n[Server Event]", data)

                # If the server created an assistant message, display it
                if data.get("type") == "conversation.item.created":
                    item = data.get("item", {})
                    if item.get("role") == "assistant":
                        content_list = item.get("content", [])
                        for c in content_list:
                            if c["type"] == "output_text":
                                print("\nAssistant Response:", c["text"])

        except websockets.ConnectionClosedOK:
            print("WebSocket closed gracefully.")
        except Exception as e:
            print("Error reading from WebSocket:", e)


# Run it
await realtime_text_chat(ephemeral_key)
