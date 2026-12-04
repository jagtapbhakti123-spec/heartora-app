
import streamlit as st
import base64

# ==========================================
# HEARTORA
# ==========================================

st.set_page_config(
    page_title="Heartora",
    page_icon="💜",
    layout="wide"
)

# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "messages": [],
    "background": "Lavender",
    "dialogue": "",
    "last_transcript": "",
    "voice_bytes": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ==========================================
# PRIVATE BACKGROUND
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
# LIVE DICTATION COMPONENT
# ==========================================

HTML = """
<div id="heartora-box">
    <div class="heartora-title">
        🎙️ Heartora Live Voice Typing
    </div>

    <p>
        Tap Start and speak. Your words will appear below.
    </p>

    <div class="heartora-buttons">
        <button id="start-btn">🎙️ Start speaking</button>
        <button id="stop-btn" disabled>⏹ Stop</button>
    </div>

    <div id="status">Ready to listen</div>

    <div class="preview">
        <strong>Your words:</strong>
        <p id="live-text">Your spoken words will appear here...</p>
    </div>

    <div id="support-message"></div>
</div>

<style>
#heartora-box {
    padding: 18px;
    border: 1px solid #d8c5ef;
    border-radius: 15px;
    background: white;
    color: #292038;
    font-family: sans-serif;
}
.heartora-title {
    font-size: 20px;
    font-weight: bold;
    color: #6425C5;
}
.heartora-buttons {
    display: flex;
    gap: 10px;
    margin: 15px 0;
}
#heartora-box button {
    padding: 11px 17px;
    border: none;
    border-radius: 9px;
    cursor: pointer;
    background: #6425C5;
    color: white;
    font-weight: bold;
}
#heartora-box button:disabled {
    opacity: 0.45;
    cursor: not-allowed;
}
#status {
    color: #6425C5;
    margin: 10px 0;
}
.preview {
    padding: 14px;
    background: #F4ECFF;
    border-radius: 10px;
    min-height: 80px;
}
#live-text {
    white-space: pre-wrap;
}
#support-message {
    color: #a33;
    margin-top: 10px;
}
</style>
"""

JS = """
export default function(component) {

    const { parentElement, data, setStateValue } = component;

    const startButton = parentElement.querySelector("#start-btn");
    const stopButton = parentElement.querySelector("#stop-btn");
    const status = parentElement.querySelector("#status");
    const liveText = parentElement.querySelector("#live-text");
    const support = parentElement.querySelector("#support-message");

    const SpeechRecognition =
        window.SpeechRecognition ||
        window.webkitSpeechRecognition;

    let recognition = null;
    let mediaRecorder = null;
    let mediaStream = null;
    let audioChunks = [];
    let finalTranscript = "";
    let interimTranscript = "";
    let active = false;

    function showText() {
        liveText.textContent =
            (finalTranscript + " " + interimTranscript).trim()
            || "Listening for your words...";
    }

    startButton.onclick = async () => {

        if (!SpeechRecognition) {
            support.textContent =
                "Live speech recognition is not supported in this browser. Try an updated supported browser.";
            return;
        }

        try {

            mediaStream = await navigator.mediaDevices.getUserMedia({
                audio: true
            });

            audioChunks = [];
            finalTranscript = "";
            interimTranscript = "";

            mediaRecorder = new MediaRecorder(mediaStream);

            mediaRecorder.ondataavailable = (event) => {
                if (event.data.size > 0) {
                    audioChunks.push(event.data);
                }
            };

            mediaRecorder.onstop = async () => {

                const audioBlob = new Blob(
                    audioChunks,
                    { type: mediaRecorder.mimeType || "audio/webm" }
                );

                const reader = new FileReader();

                reader.onloadend = () => {

                    const audioBase64 = reader.result;

                    setStateValue(
                        "transcript",
                        finalTranscript.trim()
                    );

                    setStateValue(
                        "audio_base64",
                        audioBase64
                    );
                };

                reader.readAsDataURL(audioBlob);

                mediaStream.getTracks().forEach(
                    track => track.stop()
                );
            };

            mediaRecorder.start();

            recognition = new SpeechRecognition();

            recognition.lang = data.language || "en-IN";
            recognition.continuous = true;
            recognition.interimResults = true;

            recognition.onresult = (event) => {

                interimTranscript = "";

                for (
                    let i = event.resultIndex;
                    i < event.results.length;
                    i++
                ) {

                    const text = event.results[i][0].transcript;

                    if (event.results[i].isFinal) {
                        finalTranscript += text + " ";
                    } else {
                        interimTranscript += text;
                    }
                }

                showText();
            };

            recognition.onerror = (event) => {
                status.textContent =
                    "Recognition issue: " + event.error;
            };

            recognition.onend = () => {
                if (active) {
                    status.textContent =
                        "Listening stopped. Press Stop to finish.";
                }
            };

            recognition.start();

            active = true;

            status.textContent = "Listening... Speak now!";
            startButton.disabled = true;
            stopButton.disabled = false;
            showText();

        } catch (error) {

            support.textContent =
                "Microphone could not start: " + error.message;
        }
    };

    stopButton.onclick = () => {

        active = false;

        if (recognition) {
            recognition.stop();
        }

        if (
            mediaRecorder &&
            mediaRecorder.state !== "inactive"
        ) {
            mediaRecorder.stop();
        }

        status.textContent = "Recording finished.";

        startButton.disabled = false;
        stopButton.disabled = true;
    };

    return () => {

        active = false;

        if (recognition) {
            recognition.abort();
        }

        if (
            mediaRecorder &&
            mediaRecorder.state !== "inactive"
        ) {
            mediaRecorder.stop();
        }

        if (mediaStream) {
            mediaStream.getTracks().forEach(
                track => track.stop()
            );
        }
    };
}
"""

live_dictation = st.components.v2.component(
    "heartora_live_dictation",
    html=HTML,
    js=JS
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

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Conversations",
            len(st.session_state.messages)
        )

    with col2:
        st.metric("Your characters", 0)

    st.info(
        "Create a talking photo by uploading "
        "a photograph and adding your voice."
    )

# ==========================================
# CREATE TALKING PHOTO
# ==========================================

elif page == "Create Talking Photo":

    st.title("✨ Create your talking photo")

    st.write("Give your photograph a voice and a message.")

    st.divider()

    # PHOTO

    st.header("1. Character details")

    character_name = st.text_input(
        "Character name",
        placeholder="Enter a name"
    )

    photo = st.file_uploader(
        "Upload a photograph",
        type=["png", "jpg", "jpeg"]
    )

    if photo:
        st.image(
            photo,
            caption=character_name or "Your character",
            use_container_width=True
        )

    st.divider()

    # LANGUAGE

    st.header("2. Choose your speaking language")

    language = st.selectbox(
        "Select language",
        ["English", "Hindi", "Marathi"]
    )

    language_codes = {
        "English": "en-IN",
        "Hindi": "hi-IN",
        "Marathi": "mr-IN"
    }

    st.divider()

    # LIVE DICTATION

    st.header("3. Speak and watch your words appear")

    st.write(
        "Tap Start speaking. Your words should appear "
        "while you speak. Tap Stop when finished."
    )

    result = live_dictation(
        data={"language": language_codes[language]},
        key="heartora_dictation"
    )

    transcript = result.transcript or ""
    audio_base64 = result.audio_base64 or ""

    # UPDATE DIALOGUE

    if (
        transcript and
        transcript != st.session_state.last_transcript
    ):

        st.session_state.dialogue = transcript
        st.session_state.last_transcript = transcript

    # SAVE ORIGINAL AUDIO IN SESSION

    if audio_base64:

        try:
            audio_data = base64.b64decode(
                audio_base64.split(",", 1)[1]
            )

            st.session_state.voice_bytes = audio_data

        except Exception:
            st.error("Could not process the voice recording.")

    st.divider()

    # EDITABLE DIALOGUE

    st.header("4. Your written dialogue")

    dialogue = st.text_area(
        "Edit your message here",
        key="dialogue",
        height=150,
        placeholder="Your dictated words will appear here. You can also type."
    )

    if st.session_state.voice_bytes:

        st.success("Your original voice recording is ready.")

        st.audio(st.session_state.voice_bytes)

        st.download_button(
            "Download original voice recording",
            data=st.session_state.voice_bytes,
            file_name="heartora_voice.webm",
            mime="audio/webm"
        )

    st.divider()

    # PREVIEW

    st.header("5. Preview")

    st.write("**Character:**", character_name or "Unnamed")

    st.write("**Dialogue:**", dialogue or "No dialogue yet")

    if st.button(
        "💜 Prepare my Heartora creation",
        use_container_width=True
    ):

        if photo is None:
            st.warning("Please upload a photograph.")

        elif not dialogue.strip():
            st.warning("Please type or dictate a message.")

        else:

            st.session_state.messages.append({
                "character": character_name,
                "dialogue": dialogue,
                "language": language
            })

            st.success("Your creation is prepared!")

            st.info(
                "AI talking-photo generation and lip-sync "
                "will be added in a future stage."
            )

# ==========================================
# CONVERSATIONS
# ==========================================

elif page == "My Conversations":

    st.title("💬 My Conversations")

    if not st.session_state.messages:

        st.info("No conversations created yet.")

    else:

        for number, message in enumerate(
            st.session_state.messages,
            start=1
        ):

            with st.expander(
                f"Conversation {number}: "
                f"{message['character'] or 'Unnamed character'}"
            ):

                st.write("**Dialogue:**", message["dialogue"])
                st.write("**Language:**", message["language"])

# ==========================================
# SETTINGS
# ==========================================

elif page == "Settings":

    st.title("⚙️ Heartora Settings")

    st.subheader("Private background settings")

    st.write(
        "This appearance preference is for your current "
        "app session and is not included in shared messages."
    )

    selected_background = st.selectbox(
        "Choose your background",
        list(backgrounds.keys()),
        index=list(backgrounds.keys()).index(
            st.session_state.background
        )
    )

    st.session_state.background = selected_background

    st.divider()

    st.subheader("About Heartora")

    st.write("Name: Heartora")
    st.write("Concept: The Unspoken Bond")
    st.write("Tagline: Some connections need no words.")

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption("💜 Heartora | The Unspoken Bond")
