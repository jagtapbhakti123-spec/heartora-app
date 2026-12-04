
import base64
import streamlit as st

# =========================================================
# HEARTORA — THE UNSPOKEN BOND
# =========================================================

st.set_page_config(
    page_title="Heartora",
    page_icon="💜",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# 1. SESSION STATE
# =========================================================

defaults = {
    "dialogue": "",
    "conversations": [],
    "background": "Soft lavender",
    "recorded_audio": None,
    "recorded_audio_mime": "audio/webm",
    "last_audio_data": "",
    "last_applied_transcript": "",
    "go_to_create": False
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# =========================================================
# 2. BACKGROUND AND DESIGN
# =========================================================

backgrounds = {
    "Soft lavender": "#F5F0FF",
    "Warm pink": "#FFF0F5",
    "Sky blue": "#EFF7FF",
    "Cream": "#FFF9EE"
}

page_background = backgrounds[st.session_state.background]

st.markdown(
    f"""
    <style>
    .stApp {{
        background-color: {page_background};
    }}

    h1, h2, h3 {{
        color: #593B83;
    }}

    .heartora-subtitle {{
        color: #80669F;
        font-size: 16px;
    }}

    .heartora-note {{
        background: rgba(255,255,255,0.85);
        border-radius: 14px;
        padding: 16px;
        border: 1px solid #E5D9F5;
    }}

    </style>
    """,
    unsafe_allow_html=True
)

# =========================================================
# 3. LIVE DICTATION AND AUDIO RECORDING COMPONENT
# =========================================================

VOICE_HTML = """
<div id="heartora-voice">

    <h3>🎙️ Speak your message</h3>

    <p>
        Press Start speaking, speak your message,
        and press Stop when finished.
    </p>

    <div style="display:flex;gap:10px;flex-wrap:wrap;">

        <button id="startVoice" type="button">
            Start speaking
        </button>

        <button id="stopVoice" type="button" disabled>
            Stop
        </button>

    </div>

    <p id="voiceStatus" aria-live="polite">
        Ready to record
    </p>

    <div id="liveTranscript"
         style="
         background:#F7F1FF;
         border:1px solid #DCCCF4;
         border-radius:12px;
         padding:15px;
         min-height:100px;
         color:#382653;
         white-space:pre-wrap;
         ">
        Your spoken words will appear here...
    </div>

    <p style="font-size:12px;color:#766987;">
        Allow microphone permission when your browser asks.
    </p>

</div>
"""

VOICE_CSS = """
#heartora-voice {
    font-family: sans-serif;
    color: #493366;
}

#heartora-voice button {
    border: 0;
    border-radius: 10px;
    padding: 11px 17px;
    font-weight: 600;
    cursor: pointer;
    background: #7446A6;
    color: white;
}

#heartora-voice button:disabled {
    opacity: 0.45;
    cursor: not-allowed;
}
"""

VOICE_JS = r"""
export default function(component) {

    const root = component.parentElement;

    const startButton = root.querySelector("#startVoice");
    const stopButton = root.querySelector("#stopVoice");
    const status = root.querySelector("#voiceStatus");
    const transcriptBox = root.querySelector("#liveTranscript");

    if (root.__heartoraVoiceReady) {
        return;
    }

    root.__heartoraVoiceReady = true;

    let recognition = null;
    let mediaRecorder = null;
    let mediaStream = null;

    let audioChunks = [];
    let finalText = "";

    let stoppedByUser = false;
    let recording = false;

    const SpeechRecognition =
        window.SpeechRecognition ||
        window.webkitSpeechRecognition;

    function setStatus(message) {
        status.textContent = message;
    }

    function showTranscript() {

        const interim = recognition
            ? recognition.__interimText || ""
            : "";

        const combined =
            (finalText + " " + interim).trim();

        transcriptBox.textContent =
            combined || "Listening...";

    }

    function stopRecognition() {

        if (recognition) {
            try {
                recognition.stop();
            } catch (error) {}
        }

    }

    async function startRecording() {

        if (!SpeechRecognition) {

            setStatus(
                "Speech recognition is not supported. Try an updated Chrome or Edge browser."
            );

            return;
        }

        if (!navigator.mediaDevices ||
            !navigator.mediaDevices.getUserMedia) {

            setStatus(
                "Microphone access is unavailable. Open the app in a secure browser connection."
            );

            return;
        }

        try {

            stoppedByUser = false;
            recording = false;

            finalText = "";
            audioChunks = [];

            transcriptBox.textContent =
                "Waiting for microphone permission...";

            mediaStream =
                await navigator.mediaDevices.getUserMedia({
                    audio: true
                });

            if (!window.MediaRecorder) {
                throw new Error(
                    "Audio recording is not supported by this browser."
                );
            }

            const mimeOptions = [
                "audio/webm;codecs=opus",
                "audio/webm",
                "audio/mp4"
            ];

            let selectedMime = "";

            for (const type of mimeOptions) {

                if (MediaRecorder.isTypeSupported(type)) {
                    selectedMime = type;
                    break;
                }

            }

            mediaRecorder = selectedMime
                ? new MediaRecorder(
                    mediaStream,
                    { mimeType: selectedMime }
                )
                : new MediaRecorder(mediaStream);

            mediaRecorder.ondataavailable = function(event) {

                if (event.data && event.data.size > 0) {
                    audioChunks.push(event.data);
                }

            };

            mediaRecorder.onstop = function() {

                const mime =
                    mediaRecorder.mimeType || "audio/webm";

                const audioBlob = new Blob(
                    audioChunks,
                    { type: mime }
                );

                const reader = new FileReader();

                reader.onloadend = function() {

                    const dataUrl = reader.result || "";

                    const base64Audio =
                        String(dataUrl).split(",")[1] || "";

                    component.setStateValue(
                        "transcript",
                        finalText.trim()
                    );

                    component.setStateValue(
                        "audio_data",
                        base64Audio
                    );

                    component.setStateValue(
                        "audio_mime",
                        mime
                    );

                    setStatus(
                        "Recording saved. Your text and audio are ready."
                    );

                };

                reader.readAsDataURL(audioBlob);

                if (mediaStream) {

                    mediaStream.getTracks().forEach(
                        track => track.stop()
                    );

                    mediaStream = null;
                }

            };

            recognition = new SpeechRecognition();

            recognition.lang =
                component.data?.language || "en-IN";

            recognition.continuous = true;
            recognition.interimResults = true;

            recognition.__interimText = "";

            recognition.onresult = function(event) {

                let interim = "";

                for (
                    let i = event.resultIndex;
                    i < event.results.length;
                    i++
                ) {

                    const spokenText =
                        event.results[i][0].transcript;

                    if (event.results[i].isFinal) {

                        finalText += spokenText + " ";

                    } else {

                        interim += spokenText;

                    }

                }

                recognition.__interimText = interim;

                showTranscript();

            };

            recognition.onerror = function(event) {

                setStatus(
                    "Speech recognition: " + event.error
                );

                if (
                    event.error === "not-allowed" ||
                    event.error === "service-not-allowed"
                ) {

                    stoppedByUser = true;
                    recording = false;

                    if (
                        mediaRecorder &&
                        mediaRecorder.state !== "inactive"
                    ) {
                        mediaRecorder.stop();
                    }

                    startButton.disabled = false;
                    stopButton.disabled = true;

                }

            };

            recognition.onend = function() {

                if (recording && !stoppedByUser) {

                    try {
                        recognition.start();
                    } catch (error) {}

                }

            };

            // Start the recorder only once.
            mediaRecorder.start(500);

            // Start speech recognition.
            recognition.start();

            recording = true;

            startButton.disabled = true;
            stopButton.disabled = false;

            setStatus("Listening and recording...");

        } catch (error) {

            recording = false;

            startButton.disabled = false;
            stopButton.disabled = true;

            setStatus(
                "Could not start: " + error.message
            );

            if (mediaStream) {

                mediaStream.getTracks().forEach(
                    track => track.stop()
                );

                mediaStream = null;

            }

        }

    }

    function stopRecording() {

        stoppedByUser = true;
        recording = false;

        stopRecognition();

        startButton.disabled = false;
        stopButton.disabled = true;

        if (
            mediaRecorder &&
            mediaRecorder.state !== "inactive"
        ) {

            mediaRecorder.stop();

            setStatus("Processing your recording...");

        } else {

            setStatus("No recording was active.");

        }

        transcriptBox.textContent =
            finalText.trim() || "No words were recognised.";

    }

    startButton.addEventListener(
        "click",
        startRecording
    );

    stopButton.addEventListener(
        "click",
        stopRecording
    );

    return function() {

        stoppedByUser = true;
        recording = false;

        stopRecognition();

        if (
            mediaRecorder &&
            mediaRecorder.state !== "inactive"
        ) {

            try {
                mediaRecorder.stop();
            } catch (error) {}

        }

        if (mediaStream) {

            mediaStream.getTracks().forEach(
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

# =========================================================
# 4. SAMPLE SPOKEN MESSAGES
# =========================================================

SAMPLE_HTML = """
<div id="heartora-samples">

    <h3>🔊 Listen to sample messages</h3>

    <p>
        These examples use the speech voices available
        in your browser.
    </p>

    <button data-sample="Happy Birthday! I hope your day is full of joy and beautiful memories.">
        Birthday message
    </button>

    <button data-sample="Even when we are far apart, you are always remembered with love.">
        Emotional message
    </button>

    <button data-sample="Hello! Just checking in. I hope you are having a lovely day.">
        Friendly message
    </button>

    <button id="stopSample">
        Stop sample
    </button>

    <p id="sampleStatus" aria-live="polite"></p>

</div>
"""

SAMPLE_CSS = """
#heartora-samples {
    font-family: sans-serif;
    color: #493366;
}

#heartora-samples button {
    margin: 4px;
    padding: 10px 13px;
    border: 0;
    border-radius: 9px;
    background: #7446A6;
    color: white;
    cursor: pointer;
}
"""


SAMPLE_JS = r"""
export default function(component) {

    const root = component.parentElement;

    const status = root.querySelector("#sampleStatus");
    const buttons = root.querySelectorAll("[data-sample]");
    const stopButton = root.querySelector("#stopSample");

    if (!status || !buttons.length || !stopButton) {
        return;
    }

    function playSample(message) {

        if (!window.speechSynthesis ||
            !window.SpeechSynthesisUtterance) {

            status.textContent =
                "Your browser does not support speech playback.";

            return;
        }

        const speaker = window.speechSynthesis;

        speaker.cancel();
        speaker.resume();

        const speech =
            new SpeechSynthesisUtterance(message);

        speech.lang = "en-IN";
        speech.rate = 0.9;
        speech.pitch = 1;
        speech.volume = 1;

        const voices = speaker.getVoices();

        const voice =
            voices.find(v => v.lang === "en-IN") ||
            voices.find(v => v.lang.startsWith("en"));

        if (voice) {
            speech.voice = voice;
        }

        speech.onstart = () => {
            status.textContent = "Playing sample...";
        };

        speech.onend = () => {
            status.textContent = "Sample finished.";
        };

        speech.onerror = (event) => {
            status.textContent =
                "Playback error: " + event.error;
        };

        try {
            speaker.speak(speech);
            status.textContent = "Preparing sample...";
        } catch (error) {
            status.textContent =
                "Error: " + error.message;
        }
    }

    buttons.forEach(button => {
        button.addEventListener("click", () => {
            const message =
                button.getAttribute("data-sample");

            playSample(message);
        });
    });

    stopButton.addEventListener("click", () => {
        window.speechSynthesis.cancel();
        status.textContent = "Playback stopped.";
    });

    return () => {
        window.speechSynthesis.cancel();
    };
}
"""

export default function(component) {

    const root = component.parentElement;

    if (root.__heartoraSamplesReady) {
        return;
    }

    root.__heartoraSamplesReady = true;

    const status =
        root.querySelector("#sampleStatus");

    const buttons =
        root.querySelectorAll("[data-sample]");

    const stopButton =
        root.querySelector("#stopSample");

    buttons.forEach(button => {

        button.addEventListener("click", () => {

            if (!("speechSynthesis" in window)) {

                status.textContent =
                    "Speech playback is not supported.";

                return;
            }

            window.speechSynthesis.cancel();

            const message =
                button.getAttribute("data-sample");

            const speech =
                new SpeechSynthesisUtterance(message);

            speech.lang = "en-IN";

            speech.onstart = () => {
                status.textContent = "Playing sample...";
            };

            speech.onend = () => {
                status.textContent = "Sample finished.";
            };

            speech.onerror = () => {
                status.textContent = "Could not play sample.";
            };

            window.speechSynthesis.speak(speech);

        });

    });

    stopButton.addEventListener("click", () => {

        if ("speechSynthesis" in window) {
            window.speechSynthesis.cancel();
        }

        status.textContent = "Playback stopped.";

    });

    return function() {

        if ("speechSynthesis" in window) {
            window.speechSynthesis.cancel();
        }

    };

}
"""

sample_component = st.components.v2.component(
    "heartora_sample_messages",
    html=SAMPLE_HTML,
    css=SAMPLE_CSS,
    js=SAMPLE_JS
)

# =========================================================
# 5. SIDEBAR NAVIGATION
# =========================================================

st.sidebar.title("💜 Heartora")

st.sidebar.caption(
    "Some connections need no words."
)

page = st.sidebar.radio(
    "Navigate",
    [
        "Home",
        "Create Talking Photo",
        "My Conversations",
        "Settings"
    ]
)

# =========================================================
# 6. HOME PAGE
# =========================================================

if page == "Home":

    st.title("💜 Welcome to Heartora")

    st.markdown(
        """
        <p class="heartora-subtitle">
        # The Unspoken Bond — turn meaningful words
        into memorable moments.
        </p>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="heartora-note">
        <b>Welcome to your Heartora prototype.</b><br><br>
        Prepare a photo, write or dictate a message,
        and add your own voice recording.
        </div>
        """,
        unsafe_allow_html=True
    )

    st.write("")

    if st.button(
        "Create a message",
        type="primary"
    ):

        st.session_state.go_to_create = True
        st.rerun()

    st.write("### What you can do")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.write("📷 **Add a photo**")

        st.caption(
            "Choose a picture you have permission to use."
        )

    with col2:

        st.write("🎙️ **Speak or type**")

        st.caption(
            "Dictate your message or type it yourself."
        )

    with col3:

        st.write("🔊 **Add audio**")

        st.caption(
            "Record your voice or upload an audio file."
        )

# =========================================================
# 7. CREATE TALKING PHOTO PAGE
# =========================================================

elif (
    page == "Create Talking Photo"
    or st.session_state.go_to_create
):

    st.session_state.go_to_create = False

    st.title("Create your Heartora message")

    st.caption(
        "Prepare your photo, message and voice recording."
    )

    # ---------------------------------------------
    # PHOTO UPLOAD
    # ---------------------------------------------

    st.subheader("1. Upload a photo")

    photo = st.file_uploader(
        "Choose your photo",
        type=["png", "jpg", "jpeg"],
        help="Upload a photo you own or have permission to use."
    )

    if photo is not None:

        st.image(
            photo,
            caption="Your selected photo",
            use_container_width=True
        )

    st.divider()

    # ---------------------------------------------
    # LIVE SPEECH INPUT
    # ---------------------------------------------

    st.subheader("2. Speak your message")

    language = st.selectbox(
        "Choose your speaking language",
        [
            "en-IN",
            "hi-IN",
            "mr-IN"
        ],
        format_func=lambda x: {
            "en-IN": "English (India)",
            "hi-IN": "Hindi (India)",
            "mr-IN": "Marathi (India)"
        }[x]
    )

    voice_result = voice_component(
        data={
            "language": language
        },
        default={
            "transcript": "",
            "audio_data": "",
            "audio_mime": ""
        },
        key="heartora_voice_instance",
        on_transcript_change=lambda: None,
        on_audio_data_change=lambda: None,
        on_audio_mime_change=lambda: None
    )

    dictated_text = (
        getattr(voice_result, "transcript", "") or ""
    )

    recorded_audio_data = (
        getattr(voice_result, "audio_data", "") or ""
    )

    recorded_audio_mime = (
        getattr(voice_result, "audio_mime", "") or ""
    )

    # Update dialogue only when a NEW transcript arrives.
    if (
        dictated_text.strip()
        and dictated_text.strip()
        != st.session_state.last_applied_transcript
    ):

        st.session_state.dialogue = dictated_text.strip()

        st.session_state.last_applied_transcript = (
            dictated_text.strip()
        )

    # ---------------------------------------------
    # SAVE RECORDED AUDIO
    # ---------------------------------------------

    if (
        recorded_audio_data
        and recorded_audio_data
        != st.session_state.last_audio_data
    ):

        try:

            st.session_state.recorded_audio = (
                base64.b64decode(recorded_audio_data)
            )

            st.session_state.recorded_audio_mime = (
                recorded_audio_mime or "audio/webm"
            )

            st.session_state.last_audio_data = (
                recorded_audio_data
            )

        except Exception:

            st.warning(
                "The recording could not be read. Please record again."
            )

    if st.session_state.recorded_audio:

        st.success("Your voice recording is ready.")

        st.audio(
            st.session_state.recorded_audio,
            format=st.session_state.recorded_audio_mime
        )

        st.download_button(
            "Download recorded voice",
            data=st.session_state.recorded_audio,
            file_name="heartora_voice.webm",
            mime=st.session_state.recorded_audio_mime
        )

    st.caption(
        "Your spoken words appear in the panel while you speak. "
        "After pressing Stop, the recognised text is transferred "
        "to the message box below."
    )

    st.divider()

    # ---------------------------------------------
    # EDITABLE DIALOGUE
    # ---------------------------------------------

    st.subheader("3. Type or edit your dialogue")

    st.text_area(
        "Your message",
        key="dialogue",
        height=160,
        placeholder=(
            "Type your message here, or use the microphone above..."
        )
    )

    st.caption(
        "You can correct the dictated text or add more words here."
    )

    st.divider()

    # ---------------------------------------------
    # AUDIO FILE UPLOAD
    # ---------------------------------------------

    st.subheader("4. Upload an existing audio file")

    uploaded_audio = st.file_uploader(
        "Choose an audio file",
        type=[
            "mp3",
            "wav",
            "m4a",
            "ogg",
            "webm"
        ],
        key="uploaded_audio"
    )

    if uploaded_audio is not None:

        st.success("Audio file uploaded.")

        st.audio(uploaded_audio)

        st.download_button(
            "Download uploaded audio",
            data=uploaded_audio.getvalue(),
            file_name=uploaded_audio.name,
            mime=(
                uploaded_audio.type
                or "application/octet-stream"
            )
        )

    st.caption(
        "Uploaded audio is previewed separately. "
        "Automatic transcription of uploaded files is not included yet."
    )

    st.divider()

    # ---------------------------------------------
    # SAMPLE AUDIO
    # ---------------------------------------------

    st.subheader("5. Listen to sample messages")

    sample_component()

    st.divider()

    # ---------------------------------------------
    # SAVE DRAFT
    # ---------------------------------------------

    st.subheader("6. Save your Heartora draft")

    if st.button(
        "Save Heartora draft",
        type="primary"
    ):

        if (
            not st.session_state.dialogue.strip()
            and photo is None
        ):

            st.warning(
                "Please add a photo or write a message first."
            )

        else:

            st.session_state.conversations.append({

                "message": st.session_state.dialogue,

                "photo_name": (
                    photo.name if photo else "No photo"
                ),

                "has_recording": (
                    st.session_state.recorded_audio is not None
                ),

                "audio_upload_name": (
                    uploaded_audio.name
                    if uploaded_audio
                    else "No uploaded audio"
                )

            })

            st.success(
                "Your draft has been saved in this app session."
            )

    st.info(
        "This prototype prepares your photo, text and audio. "
        "AI lip-sync animation and remote message delivery "
        "are not connected yet."
    )

# =========================================================
# 8. MY CONVERSATIONS
# =========================================================

elif page == "My Conversations":

    st.title("💌 My Conversations")

    st.caption(
        "Drafts saved during your current app session."
    )

    if not st.session_state.conversations:

        st.info(
            "You have not saved any drafts yet."
        )

    else:

        for number, item in enumerate(
            reversed(st.session_state.conversations),
            start=1
        ):

            with st.expander(f"Draft {number}"):

                st.write("**Message:**")

                st.write(
                    item["message"] or "No message"
                )

                st.write(
                    "**Photo:**",
                    item["photo_name"]
                )

                st.write(
                    "**Voice recording:**",
                    "Yes" if item["has_recording"] else "No"
                )

                st.write(
                    "**Uploaded audio:**",
                    item["audio_upload_name"]
                )

        if st.button("Clear session drafts"):

            st.session_state.conversations = []

            st.success("Session drafts cleared.")

            st.rerun()

    st.caption(
        "These drafts are temporary. "
        "Permanent database storage is not connected yet."
    )

# =========================================================
# 9. SETTINGS
# =========================================================

elif page == "Settings":

    st.title("⚙️ Heartora Settings")

    st.subheader("Private background")

    st.selectbox(
        "Choose your screen background",
        list(backgrounds.keys()),
        key="background"
    )

    st.caption(
        "This changes the appearance of your current app session. "
        "It is not included in saved draft messages."
    )

    st.divider()

    st.subheader("About Heartora")

    st.write("**Name:** Heartora")

    st.write("**Concept:** The Unspoken Bond")

    st.write("**Tagline:** Some connections need no words.")

    st.info(
        "This prototype does not yet include user accounts, "
        "permanent cloud storage, AI lip-sync generation "
        "or remote message delivery."
    )

# =========================================================
# 10. SIDEBAR FOOTER
# =========================================================

st.sidebar.divider()

st.sidebar.caption(
    "Heartora 💜 — The Unspoken Bond"
)
