
import streamlit as st
import base64

# ==========================================
# HEARTORA - THE UNSPOKEN BOND
# ==========================================

st.set_page_config(
    page_title="Heartora",
    page_icon="💜",
    layout="wide"
)

# ==========================================
# SESSION DATA
# ==========================================

defaults = {
    "messages": [],
    "background": "Lavender",
    "dialogue": "",
    "last_transcript": "",
    "voice_bytes": None,
    "voice_mime": "audio/webm"
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ==========================================
# BACKGROUND SETTINGS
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

    h1, h2, h3 {{
        color: #6425C5;
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# ==========================================
# LIVE VOICE COMPONENT
# ==========================================

VOICE_HTML = """
<div id="heartora-voice">
    <h3>🎙️ Heartora Live Voice Typing</h3>

    <p>Speak naturally. Your words will appear as you talk.</p>

    <button id="start">🎙️ Start speaking</button>
    <button id="stop" disabled>⏹ Stop</button>

    <p id="status">Ready to listen</p>

    <div class="preview">
        <b>Your live words:</b>
        <p id="words">Your words will appear here...</p>
    </div>

    <p id="error"></p>
</div>
"""

VOICE_CSS = """
#heartora-voice {
    padding: 18px;
    border: 1px solid #d8c5ef;
    border-radius: 14px;
    background: white;
    color: #292038;
    font-family: sans-serif;
}

#heartora-voice button {
    padding: 11px 16px;
    margin: 5px;
    border: none;
    border-radius: 9px;
    background: #6425C5;
    color: white;
    cursor: pointer;
}

#heartora-voice button:disabled {
    opacity: 0.45;
}

#heartora-voice .preview {
    background: #F4ECFF;
    padding: 14px;
    border-radius: 10px;
    min-height: 75px;
}

#heartora-voice #words {
    white-space: pre-wrap;
}

#heartora-voice #status {
    color: #6425C5;
}

#heartora-voice #error {
    color: #B42318;
}
"""

VOICE_JS = """
export default function(component) {

    const { parentElement, data, setStateValue } = component;

    const start = parentElement.querySelector("#start");
    const stop = parentElement.querySelector("#stop");
    const status = parentElement.querySelector("#status");
    const words = parentElement.querySelector("#words");
    const error = parentElement.querySelector("#error");

    const SpeechRecognition =
        window.SpeechRecognition ||
        window.webkitSpeechRecognition;

    let recognition = null;
    let recorder = null;
    let stream = null;
    let chunks = [];

    let finalText = "";
    let interimText = "";
    let active = false;
    let stoppedByUser = false;

    function displayText() {
        const text =
            (finalText + " " + interimText).trim();

        words.textContent = text || "Listening...";
    }

    function finishRecording() {

        if (!recorder || recorder.state === "inactive") {
            return;
        }

        recorder.stop();
    }

    start.onclick = async () => {

        if (!SpeechRecognition) {
            error.textContent =
                "Live dictation is not supported in this browser.";
            return;
        }

        if (!navigator.mediaDevices ||
            !navigator.mediaDevices.getUserMedia) {
            error.textContent =
                "Microphone access requires a secure browser connection.";
            return;
        }

        try {

            error.textContent = "";
            finalText = "";
            interimText = "";
            chunks = [];

            stream = await navigator.mediaDevices.getUserMedia({
                audio: true
            });

            recorder = new MediaRecorder(stream);

            recorder.ondataavailable = (event) => {
                if (event.data.size > 0) {
                    chunks.push(event.data);
                }
            };

            recorder.onstop = () => {

                const mime =
                    recorder.mimeType || "audio/webm";

                const blob = new Blob(
                    chunks,
                    { type: mime }
                );

                const reader = new FileReader();

                reader.onloadend = () => {

                    setStateValue(
                        "transcript",
                        finalText.trim()
                    );

                    setStateValue(
                        "audio_data",
                        reader.result
                    );

                    setStateValue(
                        "audio_mime",
                        mime
                    );
                };

                reader.readAsDataURL(blob);

                if (stream) {
                    stream.getTracks().forEach(
                        track => track.stop()
                    );
                }
            };

            recorder.start();

            recognition = new SpeechRecognition();

            recognition.lang = data.language || "en-IN";
            recognition.continuous = true;
            recognition.interimResults = true;

            recognition.onresult = (event) => {

                interimText = "";

                for (
                    let i = event.resultIndex;
                    i < event.results.length;
                    i++
                ) {

                    const spoken =
                        event.results[i][0].transcript;

                    if (event.results[i].isFinal) {
                        finalText += spoken + " ";
                    } else {
                        interimText += spoken;
                    }
                }

                displayText();
            };

            recognition.onerror = (event) => {
                error.textContent =
                    "Speech recognition issue: " + event.error;
            };

            recognition.onend = () => {

                if (active && !stoppedByUser) {
                    try {
                        recognition.start();
                    } catch (e) {
                        // Recognition may already be restarting.
                    }
                }
            };

            active = true;
            stoppedByUser = false;

            recognition.start();

            recorder.start(500);

            start.disabled = true;
            stop.disabled = false;

            status.textContent = "Listening... Speak now!";

        } catch (e) {

            error.textContent =
                "Could not start microphone: " + e.message;

            if (stream) {
                stream.getTracks().forEach(
                    track => track.stop()
                );
            }
        }
    };

    stop.onclick = () => {

        stoppedByUser = true;
        active = false;

        if (recognition) {
            recognition.stop();
        }

        finishRecording();

        start.disabled = false;
        stop.disabled = true;

        status.textContent = "Recording finished!";
    };

    return () => {

        active = false;
        stoppedByUser = true;

        if (recognition) {
            recognition.abort();
        }

        if (recorder && recorder.state !== "inactive") {
            recorder.stop();
        }

        if (stream) {
            stream.getTracks().forEach(
                track => track.stop()
            );
        }
    };
}
"""

voice_component = st.components.v2.component(
    "heartora_live_voice",
    html=VOICE_HTML,
    css=VOICE_CSS,
    js=VOICE_JS
)

# ==========================================
# EXAMPLE AUDIO PLAYER
# ==========================================

SAMPLE_HTML = """
<div id="sample-audio">
    <h3>🔊 Listen to sample messages</h3>

    <p>Choose an example and listen to it.</p>

    <button data-sample="birthday">
        🎂 Birthday message
    </button>

    <button data-sample="emotional">
        💜 Emotional message
    </button>

    <button data-sample="friendly">
        😊 Friendly message
    </button>

    <p id="sample-status">Choose a sample to hear it.</p>
</div>
"""

SAMPLE_CSS = """
#sample-audio {
    padding: 15px;
    background: white;
    border: 1px solid #e3d5f4;
    border-radius: 12px;
    color: #292038;
}

#sample-audio button {
    display: block;
    width: 100%;
    padding: 12px;
    margin: 8px 0;
    border: none;
    border-radius: 9px;
    background: #6425C5;
    color: white;
    cursor: pointer;
}
"""

SAMPLE_JS = """
export default function({ parentElement }) {

    const buttons =
        parentElement.querySelectorAll("[data-sample]");

    const status =
        parentElement.querySelector("#sample-status");

    const examples = {

        birthday:
            "Happy birthday! I hope your day is full of happiness and beautiful memories.",

        emotional:
            "Even when we are far apart, you are always in my thoughts.",

        friendly:
            "Hello! I have something exciting to tell you."
    };

    buttons.forEach(button => {

        button.onclick = () => {

            if (!window.speechSynthesis) {
                status.textContent =
                    "Audio playback is not supported here.";
                return;
            }

            window.speechSynthesis.cancel();

            const text =
                examples[button.dataset.sample];

            const utterance =
                new SpeechSynthesisUtterance(text);

            status.textContent = "Playing example...";

            utterance.onend = () => {
                status.textContent = "Example finished.";
            };

            window.speechSynthesis.speak(utterance);
        };
    });
}
"""

sample_component = st.components.v2.component(
    "heartora_sample_audio",
    html=SAMPLE_HTML,
    css=SAMPLE_CSS,
    js=SAMPLE_JS
)

# ==========================================
# SIDEBAR NAVIGATION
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
# HOME PAGE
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
        "Upload a photograph, add a message "
        "and prepare your Heartora creation."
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

    # PHOTO

    st.header("1. Character details")

    character_name = st.text_input(
        "Character name",
        placeholder="Enter character name"
    )

    photo = st.file_uploader(
        "Upload a photograph",
        type=["png", "jpg", "jpeg"],
        key="heartora_photo"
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
        "Select your speaking language",
        ["English", "Hindi", "Marathi"]
    )

    language_codes = {
        "English": "en-IN",
        "Hindi": "hi-IN",
        "Marathi": "mr-IN"
    }

    st.divider()

    # LIVE DICTATION

    st.header("3. Live voice typing")

    st.write(
        "Speak naturally. Your words will appear "
        "while you are talking."
    )

    voice_result = voice_component(
        data={
            "language": language_codes[language]
        },
        default={
            "transcript": "",
            "audio_data": "",
            "audio_mime": ""
        },
        key="heartora_voice"
    )

    transcript = voice_result.transcript or ""

    if (
        transcript and
        transcript != st.session_state.last_transcript
    ):

        st.session_state.dialogue = transcript
        st.session_state.last_transcript = transcript

    if voice_result.audio_data:

        try:

            encoded = voice_result.audio_data.split(",", 1)[1]

            st.session_state.voice_bytes = (
                base64.b64decode(encoded)
            )

            st.session_state.voice_mime = (
                voice_result.audio_mime or "audio/webm"
            )

        except Exception:

            st.warning("Could not process the recording.")

    st.divider()

    # AUDIO UPLOAD

    st.header("4. Upload your own audio")

    uploaded_audio = st.file_uploader(
        "Choose an audio file from your device",
        type=["mp3", "wav", "m4a", "ogg", "webm"],
        key="heartora_audio_upload"
    )

    if uploaded_audio is not None:

        st.success("Your audio file is uploaded!")

        st.audio(uploaded_audio)

        st.download_button(
            "Download uploaded audio",
            data=uploaded_audio.getvalue(),
            file_name=uploaded_audio.name,
            mime=uploaded_audio.type
        )

    st.divider()

    # EXAMPLE AUDIO

    st.header("5. Example audio messages")

    st.write(
        "Listen to sample messages using your browser's speech voice."
    )

    sample_component()

    st.markdown("**Birthday message**")

    st.write(
        "Happy birthday! I hope your day is full "
        "of happiness and beautiful memories."
    )

    st.markdown("**Emotional message**")

    st.write(
        "Even when we are far apart, "
        "you are always in my thoughts."
    )

    st.markdown("**Friendly message**")

    st.write(
        "Hello! I have something exciting to tell you."
    )

    st.divider()

    # EDITABLE DIALOGUE

    st.header("6. Your written dialogue")

    dialogue = st.text_area(
        "Edit your message here",
        key="dialogue",
        height=150,
        placeholder="Type your message or dictate it above."
    )

    st.divider()

    # ORIGINAL RECORDING

    st.header("7. Your original voice recording")

    if st.session_state.voice_bytes:

        st.success("Your microphone recording is ready!")

        st.audio(
            st.session_state.voice_bytes,
            format=st.session_state.voice_mime
        )

        extension = (
            "ogg"
            if "ogg" in st.session_state.voice_mime
            else "webm"
        )

        st.download_button(
            "Download original voice recording",
            data=st.session_state.voice_bytes,
            file_name=f"heartora_voice.{extension}",
            mime=st.session_state.voice_mime
        )

    else:

        st.info(
            "Your microphone recording will appear here "
            "after you finish speaking."
        )

    st.divider()

    # PREVIEW

    st.header("8. Preview your creation")

    st.write("**Character:**", character_name or "Unnamed")

    st.write("**Dialogue:**", dialogue or "No dialogue yet")

    if photo is not None:

        st.image(
            photo,
            caption="Character preview",
            width=300
        )

    # CREATE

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

            st.success(
                "Your Heartora creation is prepared!"
            )

            st.info(
                "AI lip-sync and talking-photo video "
                "generation will be developed next."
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

    st.subheader("Private background settings")

    st.write(
        "Choose an appearance for your own app session. "
        "This preference is not included in shared messages."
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
