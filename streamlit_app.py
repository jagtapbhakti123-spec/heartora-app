
# =========================================================
# HEARTORA STAGE 2 — MY CHARACTERS
# =========================================================

elif page == "My Characters":

    import uuid

    st.title("💜 My Characters")
    st.caption("Create and manage your AI characters.")

    st.subheader("Create a New Character")

    with st.form("create_character_form"):

        character_name = st.text_input(
            "Character Name",
            placeholder="Enter character name"
        )

        character_photo = st.file_uploader(
            "Upload Character Photo",
            type=["png", "jpg", "jpeg"]
        )

        relationship = st.selectbox(
            "Relationship",
            [
                "Family",
                "Friend",
                "Teacher",
                "Personal AI",
                "Other"
            ]
        )

        personality = st.selectbox(
            "Personality",
            [
                "Friendly",
                "Caring",
                "Funny",
                "Professional",
                "Motivational",
                "Calm"
            ]
        )

        language = st.selectbox(
            "Preferred Language",
            [
                "English",
                "Hindi",
                "Marathi"
            ]
        )

        voice = st.selectbox(
            "Preferred Voice",
            [
                "Voice 1",
                "Voice 2",
                "Voice 3"
            ]
        )

        description = st.text_area(
            "Additional Character Instructions",
            placeholder="Describe how this character should communicate..."
        )

        consent = st.checkbox(
            "I have permission to use this photo and voice identity."
        )

        submitted = st.form_submit_button(
            "💜 Save Character",
            type="primary"
        )

        if submitted:

            if not character_name.strip():
                st.error("Please enter a character name.")

            elif character_photo is None:
                st.error("Please upload a character photo.")

            elif not consent:
                st.error("Please confirm permission to use this photo.")

            else:

                character = {
                    "id": str(uuid.uuid4()),
                    "name": character_name.strip(),
                    "photo": character_photo.getvalue(),
                    "relationship": relationship,
                    "personality": personality,
                    "language": language,
                    "voice": voice,
                    "description": description
                }

                st.session_state.characters.append(character)

                st.success(
                    f"{character_name} has been added to My Characters!"
                )

                st.rerun()

    st.divider()

    # DISPLAY SAVED CHARACTERS

    st.subheader("Your Saved Characters")

    if not st.session_state.characters:

        st.info(
            "No characters created yet. Create your first character above!"
        )

    else:

        for character in st.session_state.characters:

            with st.container(border=True):

                col1, col2 = st.columns([1, 2])

                with col1:
                    st.image(
                        character["photo"],
                        use_container_width=True
                    )

                with col2:

                    st.subheader(character["name"])

                    st.write(
                        "**Relationship:**",
                        character["relationship"]
                    )

                    st.write(
                        "**Personality:**",
                        character["personality"]
                    )

                    st.write(
                        "**Language:**",
                        character["language"]
                    )

                    st.write(
                        "**Voice:**",
                        character["voice"]
                    )

                    st.caption(character["description"])

                    if st.button(
                        "🗑️ Delete Character",
                        key=f"delete_{character['id']}"
                    ):

                        st.session_state.characters = [
                            c for c in st.session_state.characters
                            if c["id"] != character["id"]
                        ]

                        st.rerun()
