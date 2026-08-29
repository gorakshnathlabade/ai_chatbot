import streamlit as st
from google import genai
from google.genai import types
import io

st.set_page_config(page_title="Multi-Doc AI Chat", page_icon="💬")
st.title("Multimodal Document Chatbot")
st.write("Upload a PDF, Word Doc, Image, or Text file to chat with it!")

api_key = st.text_input("Enter your Gemini API Key:", type="password")

if api_key:
    if "ai_client" not in st.session_state:
        st.session_state.ai_client = genai.Client(api_key=api_key)

    uploaded_file = st.file_uploader(
        "Upload a document or image file:", 
        type=["txt", "pdf", "png", "jpg", "jpeg"]
    )

    if uploaded_file is not None:
        file_bytes = io.BytesIO(uploaded_file.getvalue())

        # 1. Handle file indexing safely
        if "gemini_file" not in st.session_state or st.session_state.get("file_name") != uploaded_file.name:
            with st.spinner("Uploading and indexing file in Gemini engine..."):
                gemini_file = st.session_state.ai_client.files.upload(
                    file=file_bytes,
                    config=types.UploadFileConfig(
                        display_name=uploaded_file.name,
                        mime_type=uploaded_file.type
                    )
                )
                st.session_state.gemini_file = gemini_file
                st.session_state.file_name = uploaded_file.name
                
                # Reset chat states on fresh file upload
                st.session_state.messages = []
                st.session_state.chat = st.session_state.ai_client.chats.create(
                    model='gemini-3.6-flash',
                    config=types.GenerateContentConfig(
                        system_instruction=(
                            "You are a strict document assistant. You have access to the following  document text, which is my CV:\n\n"
                            f"{file_bytes}\n\n"
                            "Your job is to answer user questions using ONLY the information provided above. "
                            "If the answer cannot be found in the document, politely reply: 'I cannot find that information in the provided document.'"
                            )
                        )
                )

        # 2. Render existing message history UI
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.write(msg["text"])

        # 3. Dynamic Chat Interaction Flow
        if user_prompt := st.chat_input("Ask something about your document..."):
            
            # Display user's text on UI
            with st.chat_message("user"):
                st.write(user_prompt)
            st.session_state.messages.append({"role": "user", "text": user_prompt})

            # Assemble content components
            # If it's the very first message, pair the text prompt directly with the file object
            if len(st.session_state.messages) == 1:
                content_payload = [st.session_state.gemini_file, user_prompt]
            else:
                content_payload = user_prompt

            # Stream the generated response safely
            with st.chat_message("model"):
                response_placeholder = st.empty()
                full_response = ""
                
                with st.spinner("Thinking..."):
                    response = st.session_state.chat.send_message(content_payload)
                    full_response = response.text
                    response_placeholder.write(full_response)
            
            # Commit model's reply to local cache
            st.session_state.messages.append({"role": "model", "text": full_response})
    
