'''import streamlit as st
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
                        "You are a strict document assistant. Use ONLY this text to answer:\n\n"
                        f"{document_content}\n\n"
                        "If the answer is missing, say: 'I cannot find that information.'"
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
