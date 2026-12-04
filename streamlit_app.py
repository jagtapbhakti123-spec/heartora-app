    )

    if recording and recording.get("bytes"):
        recording_id = recording.get("id")
        if recording_id != st.session_state.last_recording_id:
            st.session_state.last_recording_id = recording_id
            st.session_state.latest_audio_bytes = recording["bytes"]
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
    )
    if typed_audio is not None:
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
            with st.container(border=True):
                st.write(message["text"])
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
