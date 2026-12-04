    import io
import json
import uuid
from datetime import datetime
from pathlib import Path

import streamlit as st
import speech_recognition as sr
from streamlit_mic_recorder import mic_recorder

# ------------------------------------------------------------
# HEARTORA - clean Streamlit starter app
# Voice recording uses streamlit-mic-recorder (legacy v1 component)
# and does NOT use the Bidi voice_component that caused the error.
# ------------------------------------------------------------

APP_DIR = Path("heartora_data")
AUDIO_DIR = APP_DIR / "audio"
PHOTO_DIR = APP_DIR / "photos"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)
PHOTO_DIR.mkdir(parents=True, exist_ok=True)

st.set_page_config(
    page_title="Heartora",
    page_icon="💜",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------- Styling ---------------------------
st.markdown(
    """
    <style>
    .stApp { background: #f7f2ff; }
    [data-testid="stSidebar"] { background: #fffaff; }
    .heartora-title { color: #67418a; font-size: 2.2rem; font-weight: 800; }
    .heartora-subtitle { color: #806c91; font-size: 1rem; }
    .panel {
        background: rgba(255,255,255,.88);
        border: 1px solid #eadcf5;
        border-radius: 18px;
        padding: 1.1rem 1.2rem;
        margin-bottom: .8rem;
    }
    .small-note { color: #776783; font-size: .9rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------ Session state ------------------------
defaults = {
    "page": "Home",
    "characters": [],
    "messages": [],
    "draft_message": "",
    "latest_audio_bytes": None,
    "latest_audio_name": None,
    "last_recording_id": None,
    "language": "English (India)",
    "character_name": "",
    "character_bio": "",
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

LANGUAGES = {
    "English (India)": "en-IN",
    "Hindi": "hi-IN",
    "Marathi": "mr-IN",
}

# --------------------------- Helpers ---------------------------
def save_uploaded_file(uploaded_file, folder: Path, suffix: str):
    """Save an uploaded file with a safe generated filename."""
    if uploaded_file is None:
        return None
    filename = f"{uuid.uuid4().hex}{suffix}"
    path = folder / filename
    path.write_bytes(uploaded_file.getvalue())
    return str(path)


def transcribe_wav(audio_bytes: bytes, language_code: str) -> str:
    """Transcribe a WAV recording using Google's Speech Recognition service."""
    recognizer = sr.Recognizer()
    with sr.AudioFile(io.BytesIO(audio_bytes)) as source:
        audio_data = recognizer.record(source)
    return recognizer.recognize_google(audio_data, language=language_code)


def add_message(text: str, audio_bytes=None):
    clean_text = text.strip()
    if not clean_text:
        return
    audio_path = None
    if audio_bytes:
        audio_path = save_uploaded_file(
            type("AudioUpload", (), {"getvalue": lambda self: audio_bytes})(),
            AUDIO_DIR,
            ".wav",
        )
    st.session_state.messages.append(
        {
            "text": clean_text,
            "created_at": datetime.now().strftime("%d %b %Y, %I:%M %p"),
            "audio_path": audio_path,
        }
    )


def page_header(title: str, subtitle: str):
    st.markdown(f'<div class="heartora-title">{title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="heartora-subtitle">{subtitle}</div>', unsafe_allow_html=True)
    st.write("")


# ---------------------------- Sidebar ---------------------------
with st.sidebar:
    st.markdown("## 💜 Heartora")
    st.caption("Some connections need no words.")
    st.divider()
    page = st.radio(
        "YOUR SPACE",
        ["Home", "Create Talking Photo", "My Conversations", "Settings"],
        key="page",
        label_visibility="visible",
    )
    st.divider()
    st.caption("The Unspoken Bond")
    st.caption("Prototype version")

# ----------------------------- Home -----------------------------
if page == "Home":
    page_header(
        "Every connection starts somewhere ✨",
        "Create a character, record a message, and keep meaningful conversations together.",
    )
    c1, c2, c3 = st.columns(3)
    c1.metric("Characters", len(st.session_state.characters))
    c2.metric("Messages", len(st.session_state.messages))
    c3.metric("Voice language", st.session_state.language)

    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.subheader("Welcome to Heartora")
    st.write(
        "This starter version supports photo uploads, typed messages, microphone "
        "recording, speech-to-text after recording, and saving recorded audio."
    )    st.info(
        "Important: this version does not yet animate a photo or create lip-sync video. "
        "That requires a separate talking-photo/lip-sync service."
    )
    st.markdown("</div>", unsafe_allow_html=True)

    left, right = st.columns(2)
    with left:
        if st.button("＋ Create a talking-photo project", use_container_width=True):
            st.session_state.page = "Create Talking Photo"
            st.rerun()
    with right:
        if st.button("💬 Open my conversations", use_container_width=True):
            st.session_state.page = "My Conversations"
            st.rerun()

# ---------------------- Create Talking Photo --------------------
elif page == "Create Talking Photo":
    page_header(
        "Create Talking Photo",
        "Add a photo and prepare the message or voice recording for your project.",
    )

    with st.form("character_form", clear_on_submit=False):
        uploaded_photo = st.file_uploader(
            "Upload a character photo",
            type=["png", "jpg", "jpeg"],
            help="Only use a photo you own or have permission to use. Get the person's consent.",
        )
        character_name = st.text_input(
            "Character name", value=st.session_state.character_name
        )
        character_bio = st.text_area(
            "Short introduction", value=st.session_state.character_bio
        )
        save_character = st.form_submit_button("Save character", use_container_width=True)

    if uploaded_photo is not None:
        st.image(uploaded_photo, caption="Photo preview", width=260)

    if save_character:
        if not character_name.strip():
            st.warning("Please enter a character name.")
        else:
            photo_path = save_uploaded_file(uploaded_photo, PHOTO_DIR, Path(uploaded_photo.name).suffix.lower()) if uploaded_photo else None
            st.session_state.characters.append(
                {
                    "name": character_name.strip(),
                    "bio": character_bio.strip(),
                    "photo_path": photo_path,
                }
            )
            st.session_state.character_name = character_name
            st.session_state.character_bio = character_bio
            st.success(f"{character_name} was saved.")

    st.divider()
    st.subheader("Prepare a message")
    st.selectbox("Speech recognition language", list(LANGUAGES.keys()), key="language")
    st.markdown("#### 🎙️ Record voice and convert it to text")
    st.caption(
        "Press Start recording, speak, then press Stop recording. "
        "The transcript appears after you stop; the WAV recording is kept for this session."
    )

    # This is a v1 component. It replaces the old voice_component call that
    # triggered BidiComponentInvalidDefaultKeyError.
    recording = mic_recorder(
        start_prompt="Start recording",
        stop_prompt="Stop recording",
        just_once=True,
        use_container_width=True,
        format="wav",
        key="heartora_message_recorder_v1",
    )

    if recording and recording.get("bytes"):
        recording_id = recording.get("id")
        if recording_id != st.session_state.last_recording_id:
            st.session_state.last_recording_id = recording_id            st.session_state.latest_audio_bytes = recording["bytes"]
            st.session_state.latest_audio_name = f"heartora_voice_{recording_id}.wav"
            st.success("Voice recording captured.")
            st.audio(recording["bytes"], format="audio/wav")
            try:
                transcript = transcribe_wav(
                    recording["bytes"],
                    LANGUAGES[st.session_state.language],
                )
                existing = st.session_state.draft_message.strip()
                st.session_state.draft_message = (
                    f"{existing} {transcript}".strip() if existing else transcript
                )
                st.success("Speech converted to text. You can edit it in the message box.")
                st.rerun()
            except sr.UnknownValueError:
                st.warning(
                    "The speech could not be understood. Your audio is still recorded; "
                    "you can type the message manually."
                )
            except sr.RequestError:
                st.error(
                    "Speech recognition service could not be reached. "
                    "Your audio is still recorded; try again later or type the message."
                )
            except Exception as exc:
                st.error(f"Transcription error: {exc}")

    # Render the text box AFTER processing the microphone result. This lets
    # the transcript safely populate the widget's session-state value.
    st.text_area(
        "Type your message or dictate it using the microphone above",
        key="draft_message",
        height=130,
        placeholder="Write your message here...",
    )

    if st.session_state.latest_audio_bytes:
        st.download_button(
            "⬇️ Download latest voice recording",
            data=st.session_state.latest_audio_bytes,
            file_name=st.session_state.latest_audio_name or "heartora_voice.wav",
            mime="audio/wav",
            use_container_width=True,
        )

    typed_audio = st.file_uploader(
        "Or upload an existing audio file",
        type=["wav", "mp3", "m4a", "ogg"],
        key="existing_audio_upload",
    )   if typed_audio is not None:
        st.audio(typed_audio)
        st.caption("Uploaded audio preview. It is not automatically transcribed in this starter version.")

    if st.button("Save message to My Conversations", type="primary", use_container_width=True):
        if not st.session_state.draft_message.strip():
            st.warning("Please type a message or record your voice first.")
        else:
            add_message(
                st.session_state.draft_message,
                st.session_state.latest_audio_bytes,
            )
            st.session_state.draft_message = ""
            st.session_state.latest_audio_bytes = None
            st.session_state.latest_audio_name = None
            st.success("Your message was saved in My Conversations.")

# ------------------------ My Conversations -----------------------
elif page == "My Conversations":
    page_header(
        "My Conversations 💬",
        "Messages saved during this app session appear here.",
    )
    if not st.session_state.messages:
        st.info("No messages yet. Create a message in the Create Talking Photo section.")
    else:
        for index, message in enumerate(reversed(st.session_state.messages), start=1):
            with st.container(border=True):               st.write(message["text"])
                st.caption(message["created_at"])
                audio_path = message.get("audio_path")
                if audio_path and Path(audio_path).exists():
                    audio_bytes = Path(audio_path).read_bytes()
                    st.audio(audio_bytes, format="audio/wav")
                    st.download_button(
                        "Download audio",
                        data=audio_bytes,
                        file_name=f"heartora_message_{index}.wav",
                        mime="audio/wav",
                        key=f"download_message_{index}",
                    )

# ----------------------------- Settings --------------------------
elif page == "Settings":
    page_header("Settings ⚙️", "Manage your basic Heartora preferences.")
    st.selectbox("Default speech recognition language", list(LANGUAGES.keys()), key="language")
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.subheader("Privacy reminder")
    st.write(
        "Use photos and voice recordings only with the owner's permission. "
        "This starter app stores recordings in the app's local session/project folder; "
        "do not upload private recordings to a public repository."
    )
    st.markdown("</div>", unsafe_allow_html=True)

st.divider()
st.caption("Heartora prototype • Voice transcription happens after you stop recording.")
