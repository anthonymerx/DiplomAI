# DiplomAI Realtime (Text + Audio) – Streamlit App

DiplomAI is an **LLM-powered assistant** designed to help with real-time (or near real-time) conflict resolution scenarios. This repository’s `Streamlit/` directory contains a **Streamlit-based** demo that showcases both **text-only** and **audio** interactions with OpenAI’s Realtime API. While the ultimate vision is a robust, live mediator for interpersonal conflicts, this prototype demonstrates key functionalities in a simplified manner.

## Features

- **Realtime Session Creation**  
  Automatically sets up ephemeral sessions on OpenAI’s Realtime API, enabling short-lived but dynamic interactions.

- **Text Chat**  
  - Send user messages to the Realtime API and receive immediate text responses from GPT-4-based models.  
  - Ideal for text-based conflict resolution or quick Q&A.

- **Audio Upload** (Prototype)  
  - Upload a short `.wav` or `.pcm` file (16-bit PCM), which the app sends to the Realtime API.  
  - The API transcribes it (if configured) and returns an assistant response.  
  - Demonstrates how audio inputs might be integrated for real-time voice mediation in the future.

- **Streamlit Interface**  
  - A minimal, user-friendly web UI that you can host on Hugging Face Spaces or any Streamlit-compatible platform.  
  - Maintains a simple chat history in `session_state`.

## Technology Stack

- **Python 3.9+** (suitable for LLM and audio libraries)  
- **Streamlit** for the web interface and user interaction.  
- **websockets** (version 10.4) for connecting to the OpenAI Realtime API.  
- **requests** for ephemeral session creation.  
- **nest_asyncio** to allow async event loops in Streamlit.  
- **OpenAI Realtime API** as the LLM backend (GPT-4 “omni” or “mini” realtime models).  

## Setup & Installation

1. **Clone the Repo**  
   ```bash
   git clone https://github.com/anthonymerx/DiplomAI.git
   cd DiplomAI/HuggingFace_Streamlit
   ```

2. **Create or Edit** `requirements.txt`
Ensure it contains:
   ```bash
    streamlit
    websockets==10.4
    nest_asyncio
    requests
    openai
   ```

(You can add other libraries if needed.)

3. **Install Dependencies**
   ```bash
    pip install -r requirements.txt
   ```

4. **Set Your OpenAI API Key**

- If running locally, you can export `OPENAI_API_KEY` as an environment variable:
   
   ```bash
    export OPENAI_API_KEY="sk-..."
   ```

- Or if hosting on Hugging Face Spaces, store it as a secret named `OPENAI_API_KEY`.

5. **Run Streamlit**

   ```bash
    streamlit run app.py
   ```

Then open the local URL (e.g., `http://localhost:8501`) in your browser.


## Usage

1. Create a New Session
- Click the “Create New Session” button.
- The app calls `POST /v1/realtime/sessions` to get an ephemeral key.

2. Send Text Messages
- Type text in the input box, hit “Send Text,” and watch the assistant respond in the conversation area.

3. (Optional) Upload Audio
- Choose a `.wav` or `.pcm` file.
- Send it with “Send Audio.” The server attempts to transcribe or respond accordingly.
- This is an early prototype for voice-based conflict resolution.

4. Clear Chat
- Clears the local conversation log, but the ephemeral session on the server might still expire after about 60 seconds.


## Known Limitations
- Ephemeral Session Expiration: The ephemeral key often expires within ~60 seconds. If you wait too long between messages, you may need to create a new session.
- Audio Streaming vs. Upload: This is a simplified approach (upload file → single chunk). True live streaming would involve WebRTC and partial transcripts.
- Model Forcing “Audio”: Some GPT-4 Realtime snapshots automatically enable “audio” modality, making pure text usage trickier.
- Prototype: This app is an experimental proof-of-concept; security, reliability, and advanced conflict-resolution logic are not fully implemented.

## Contributing
1) Fork the repository and create a new branch.
2) Make your changes or add new features.
3) Submit a Pull Request, describing the changes you made and their purpose.

## License

MIT License – This project is open-source. Feel free to adapt and build upon it with proper attribution.

## Acknowledgments
- OpenAI for providing the Realtime API.
- The open-source community for libraries like Streamlit, websockets, and more.
- Everyone who tested, gave feedback, or contributed to DiplomAI’s vision of real-time conflict resolution.

## Author

Anthony Mercer - https://www.upwork.com/freelancers/~01b9d171164a005062
