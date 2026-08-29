'''
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="Chat AI", page_icon="", layout="centered")
st.title("Custom Chatbot")
st.write("Upload a document and ask questions about its content")

ai_client=genai.Client(api_key="")

try:
    with open("cv.txt", "r", encoding="utf-8") as file:
        document_content=file.read()
except FileNotFounfError:
    print("please check the file name and location")
    exit()

print("Document loaded successfully")

chat=ai_client.chats.create(
    model="gemini-3.6-flash",
    config=types.GenerateContentConfig(
        system_instruction=(
            "You are a strict document assistant. You have access to the following  document text, which is my CV:\n\n"
            f"{document_content}\n\n"
            "Your job is to answer user questions using ONLY the information provided above. "
            "If the answer cannot be found in the document, politely reply: 'I cannot find that information in the provided document.'"
            )
        )
    )

print("\nChatbot ready, ask me anything about your document(type 'quit' or 'exit' to close the program)\n")

while True:
    user_input=input("You:")

    if user_input.lower() in ['quit','exit']:
        print("GoodBye")
        break
    if not user_input.strip():
        continue

    print("Thinking....")

    response=chat.send_message(user_input)

    print(f"\nAI: {response.text}\n")

    print("-" * 40)

'''

'''
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="Document Chatbot - AI", page_icon="")
st.title("Custom Document Chatbot")
st.write("Upload a document and ask questions about its content.")

api_key = st.text_input("Enter your Gemini API Key:", type="password")

if api_key:
    # FIX: Save the initialized client so it never closes across script re-runs 📚
    if "ai_client" not in st.session_state:
        st.session_state.ai_client = genai.Client(api_key=api_key)

    uploaded_file = st.file_uploader("Upload a text knowledge file (.txt)", type=["txt"])

    if uploaded_file is not None:
        document_content = uploaded_file.read().decode("utf-8")
        st.success("Document loaded and indexed successfully!")

        # Initialize Chat Session using the persistent client instance
        if "chat" not in st.session_state:
            st.session_state.chat = st.session_state.ai_client.chats.create(
                model='gemini-3.6-flash',
                config=types.GenerateContentConfig(
                    system_instruction=(
                        "You are an advanced, intelligent document assistant. You have full access to the attached file.\n\n"
                        "CRITICAL INSTRUCTIONS:\n"
                        "1. Base your answers strictly on the facts, data, and context present in the document.\n"
                        "2. You are fully allowed and encouraged to reason, connect dots, deduce, and calculate answers "
                        "if the user asks a trick or complex question, as long as your logic relies on the document's data.\n"
                        "3. Do not invent outside facts. If a question asks about something completely unrelated to the "
                        "document, only then should you say: 'I cannot find that information in the provided document.'"
                    )
                )
            )
            st.session_state.messages = []

        # Display Chat History
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.write(message["content"])

        # User Text Input Box
        if user_prompt := st.chat_input("Ask a question about your document..."):
            with st.chat_message("user"):
                st.write(user_prompt)
            st.session_state.messages.append({"role": "user", "content": user_prompt})

            with st.chat_message("assistant"):
                with st.spinner("Scanning..."):
                    response = st.session_state.chat.send_message(user_prompt)
                    st.write(response.text)
            st.session_state.messages.append({"role": "assistant", "content": response.text})
else:
    st.info("Please provide a Gemini API Key to activate the layout widgets.")
'''

import streamlit as st
from google import genai
from google.genai import types
import io

st.set_page_config(page_title="Multi-Doc AI Chat", page_icon="")
st.title("Multimodal Document Chatbot")
st.write("Upload a PDF, Word Doc, Image, or Text file to chat with it!")

# Check for hidden deployment secrets first
if "GEMINI_API_KEY" in st.secrets:
    api_key = st.secrets["GEMINI_API_KEY"]
else:
    api_key = st.text_input("Enter your Gemini API Key:", type="password")

if api_key:
    if "ai_client" not in st.session_state:
        st.session_state.ai_client = genai.Client(api_key=api_key)

    uploaded_file = st.file_uploader(
        "Upload a document or image file:", 
        type=["txt", "pdf", "png", "jpg", "jpeg"]
    )

    if uploaded_file is not None:
        # 💡 FIX: Keep the file object completely inside RAM (In-Memory BytesIO)
        # This completely avoids local file crashes or permission errors on the Linux server.
        file_bytes = io.BytesIO(uploaded_file.getvalue())

        if "gemini_file" not in st.session_state or st.session_state.get("file_name") != uploaded_file.name:
            with st.spinner("Uploading and indexing file in Gemini engine..."):
                
                # Pass the raw memory stream directly to the Google GenAI upload module
                gemini_file = st.session_state.ai_client.files.upload(
                    file=file_bytes,
                    config=types.UploadFileConfig(display_name=uploaded_file.name)
                )
                
                st.session_state.gemini_file = gemini_file
                st.session_state.file_name = uploaded_file.name
                st.session_state.messages = []
                
                # Establish the contextual chat stream using the smart inference instructions
                st.session_state.chat = st.session_state.ai_client.chats.create(
                    model='gemini-3.6-flash',
                    config=types.GenerateContentConfig(
                        system_instruction=(
                            "You are an advanced, intelligent document assistant. You have full access to the attached file.\n\n"
                            "CRITICAL INSTRUCTIONS:\n"
                            "1. Base your answers strictly on the facts, data, and context present in the document.\n"
                            "2. You are fully allowed and encouraged to reason, connect dots, deduce, and calculate answers "
                            "if the user asks a trick or complex question, as long as your logic relies on the document's data.\n"
                            "3. Do not invent outside facts. If a question asks about something completely unrelated to the "
                            "document, only then should you say: 'I cannot find that information in the provided document.'"
                        )
                    ),
                    history=[
                        types.Content(
                            role="user",
                            parts=[st.session_state.gemini_file]
                        )
                    ]
                )
            st.success(f"{uploaded_file.name} fully parsed!")

        # Render visible UI conversations
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.write(message["content"])

        if user_prompt := st.chat_input("Ask a question about this file..."):
            with st.chat_message("user"):
                st.write(user_prompt)
            st.session_state.messages.append({"role": "user", "content": user_prompt})

            with st.chat_message("assistant"):
                with st.spinner("Analyzing content turns..."):
                    response = st.session_state.chat.send_message(user_prompt)
                    st.write(response.text)
            st.session_state.messages.append({"role": "assistant", "content": response.text})
else:
    st.info("Please provide a Gemini API Key to activate the chat layout.")
