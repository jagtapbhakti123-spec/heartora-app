

import streamlit as st
import speech_recognition as sr
import io

# ==========================================
# HEARTORA - THE UNSPOKEN BOND
# ==========================================

st.set_page_config(
    page_title="Heartora",
    page_icon="💜",
    layout="wide"
)

# ==========================================
# SESSION SETTINGS
# ==========================================

if "spoken_text" not in st.session_state:
    st.session_state.spoken_text = ""

if "messages" not in st.session_state:
    st.session_state.messages = []

if "background" not in st.session_state:
    st.session_state.background = "Lavender"

if "character_name" not in st.session_state:
    st.session_state.character_name = ""

# ==========================================
# PRIVATE DEVICE APPEARANCE
# ==========================================

backgrounds = {
    "Lavender": "#F4ECFF",
    "Pink": "#FFF0F5",
    "White": "#FFFFFF",
    "Blue": "#EDF5FF"
}

st.markdown(
    f"""
    <style>
    .stApp {{
        background-color: {backgrounds[st.session_state.background]};
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("💜 Heartora")

page = st.sidebar.radio(
    "Navigate",
    [
        "Home",
        "Create Talking Photo",
        "My Conversations",
        "Settings"
    ]
)

st.sidebar.caption("The Unspoken Bond")

# ==========================================
# HOME
# ==========================================

if page == "Home":

    st.title("💜 Welcome to Heartora")

    st.subheader("Some connections need no words.")

    st.write(
        "Turn your memories into conversations "
        "with the power of voice and technology."
    )

    st.divider()

    st.header("Your emotional space")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Conversations",
            len(st.session_state.messages)
        )

    with col2:
        st.metric(
            "Your characters",
            0
        )

    st.info(
        "Create a talking-photo experience "
        "by uploading a photograph and adding your voice."
    )

    if st.button("Create a Talking Photo"):
        st.session_state.current_page = "Create Talking Photo"
        st.switch_page if False else None
        st.info(
            "Choose 'Create Talking Photo' from the sidebar."
        )

# ==========================================
# CREATE TALKING PHOTO
# ==========================================

elif page == "Create Talking Photo":

    st.title("✨ Create your talking photo")

    st.write(
        "Give your photograph a voice and a message."
    )

    st.divider()

    # CHARACTER DETAILS

    st.header("1. Character details")

    character_name = st.text_input(
        "Give your character a name",
        placeholder="Enter character name"
    )

    photo = st.file_uploader(
        "Upload a photograph",
        type=["png", "jpg", "jpeg"]
    )

    if photo is not None:
        st.image(
            photo,
            caption=character_name or "Your character",
            use_container_width=True
        )

    st.divider()

    # LANGUAGE

    st.header("2. Choose your language")

    language = st.selectbox(
        "Select the language for voice recognition",
        ["English", "Hindi", "Marathi"]
    )

    language_codes = {
        "English": "en-IN",
        "Hindi": "hi-IN",
        "Marathi": "mr-IN"
    }

    st.divider()

    # TYPED MESSAGE

    st.header("3. Type your dialogue")

    typed_message = st.text_area(
        "Write what your character should say",
        placeholder="Write your message here...",
        height=130
    )

    st.divider()

    # VOICE RECORDING

    st.header("4. Record your voice")

    st.write(
        "Use your microphone to record your actual voice."
    )

    recording = st.audio_input(
        "🎙️ Record your message"
    )

    if recording is not None:

        st.success("Your recording is ready!")

        st.audio(
            recording,
            format="audio/wav"
        )

        st.download_button(
            "Download original voice recording",
            data=recording,
            file_name="heartora_voice.wav",
            mime="audio/wav"
        )

        if st.button("Convert my voice into written text"):

            recognizer = sr.Recognizer()

            try:

                audio_bytes = recording.getvalue()

                audio_file = io.BytesIO(audio_bytes)

                with sr.AudioFile(audio_file) as source:

                    audio_data = recognizer.record(source)

                converted_text = recognizer.recognize_google(
                    audio_data,
                    language=language_codes[language]
                )

                st.session_state.spoken_text = converted_text

                st.success(
                    "Your spoken message has been converted!"
                )

            except sr.UnknownValueError:

                st.error(
                    "Your speech was not clear. "
                    "Please record again."
                )

            except sr.RequestError:

                st.error(
                    "Speech recognition service is unavailable. "
                    "Check your internet connection."
                )

            except Exception as error:

                st.error(f"Error: {error}")

    # CONVERTED MESSAGE

    st.divider()

    st.header("5. Your written dialogue")

    if st.session_state.spoken_text:

        st.text_area(
            "Converted voice message",
            value=st.session_state.spoken_text,
            height=120,
            disabled=True
        )

    # FINAL MESSAGE

    final_dialogue = (
        st.session_state.spoken_text
        if st.session_state.spoken_text
        else typed_message
    )

    st.divider()

    # PREVIEW

    st.header("6. Preview your creation")

    if photo is not None:
        st.image(
            photo,
            caption=character_name or "Your character"
        )

    st.write("**Character:**", character_name or "Not named")

    st.write("**Dialogue:**", final_dialogue or "No dialogue yet")

    # CREATE

    if st.button(
        "💜 Prepare my Heartora creation",
        use_container_width=True
    ):

        if photo is None:
            st.warning("Please upload a photograph.")

        elif not final_dialogue.strip() and recording is None:
            st.warning("Please type or record a message.")

        else:

            st.session_state.messages.append({
                "character": character_name,
                "dialogue": final_dialogue,
                "language": language
            })

            st.success(
                "Your Heartora creation is prepared!"
            )

            st.info(
                "Actual AI lip-sync and talking-photo video "
                "generation are the next development stage."
            )

# ==========================================
# CONVERSATIONS
# ==========================================

elif page == "My Conversations":

    st.title("💬 My Conversations")

    if len(st.session_state.messages) == 0:

        st.info("You haven't created any conversations yet.")

    else:

        for index, message in enumerate(
            st.session_state.messages,
            start=1
        ):

            with st.expander(
                f"Conversation {index}: "
                f"{message['character'] or 'Unnamed character'}"
            ):

                st.write(
                    "**Dialogue:**",
                    message["dialogue"]
                )

                st.write(
                    "**Language:**",
                    message["language"]
                )

# ==========================================
# SETTINGS
# ==========================================

elif page == "Settings":

    st.title("⚙️ Heartora Settings")

    st.subheader("Private appearance settings")

    st.write(
        "These appearance preferences are for this app session "
        "on your device. They are not included in shared messages."
    )

    selected_background = st.selectbox(
        "Choose your background",
        list(backgrounds.keys()),
        index=list(backgrounds.keys()).index(
            st.session_state.background
        )
    )

    st.session_state.background = selected_background

    st.success(
        "Your background preference has been applied."
    )

    st.divider()

    st.subheader("About Heartora")

    st.write("Name: Heartora")

    st.write("Concept: The Unspoken Bond")

    st.write("Tagline: Some connections need no words.")

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "💜 Heartora | The Unspoken Bond"
)

