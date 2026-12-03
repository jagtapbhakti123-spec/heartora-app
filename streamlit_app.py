
import streamlit as st

st.set_page_config(page_title="Heartora", page_icon="💜")

st.title("💜 Heartora")
st.subheader("Some connections need no words.")
st.write("Turn your memories into conversations.")

st.divider()

st.header("Create your talking photo")

photo = st.file_uploader(
    "Upload a photograph",
    type=["png", "jpg", "jpeg"]
)

dialogue = st.text_area(
    "What should your character say?",
    placeholder="Type your message here..."
)

audio = st.file_uploader(
    "Upload a voice recording (optional)",
    type=["mp3", "wav", "m4a"]
)

if photo:
    st.image(photo, caption="Your selected photograph")

if audio:
    st.audio(audio)

if st.button("Create Talking Photo"):
    if photo and dialogue.strip():
        st.success("Your photo and dialogue are ready!")
        st.info("AI voice and lip-sync generation will be added next.")
    else:
        st.warning("Please upload a photo and enter dialogue.")
