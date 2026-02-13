


import os
os.environ["STREAMLIT_SERVER_FILE_WATCHER_TYPE"] = "none"

import streamlit as st
import requests
import time

# ----------------------------------------
# CONFIG
# ----------------------------------------

BACKEND_URL = "http://13.126.193.8:8000"

st.set_page_config(page_title="Website RAG Chatbot", layout="centered")
st.title("🌐 Website RAG Chatbot")

# ----------------------------------------
# SESSION STATE
# ----------------------------------------

if "indexed" not in st.session_state:
    st.session_state.indexed = False

if "messages" not in st.session_state:
    st.session_state.messages = []


# ----------------------------------------
# INDEX SECTION
# ----------------------------------------

st.header("1️⃣ Index Website")

url = st.text_input("Enter website URL")

if st.button("Start Indexing"):

    if not url:
        st.error("Please enter a URL")
    else:
        try:
            response = requests.post(
                f"{BACKEND_URL}/index",
                json={"url": url}
            )

            if response.status_code != 200:
                st.error(response.json().get("detail", "Failed to start indexing"))
            else:
                st.success("Indexing started...")

                # Poll status
                with st.spinner("Indexing in progress..."):
                    while True:
                        status_res = requests.get(f"{BACKEND_URL}/status")
                        status_data = status_res.json()

                        if status_data["status"] == "completed":
                            st.success("Website indexed successfully!")
                            st.session_state.indexed = True
                            break

                        if status_data["status"] == "failed":
                            st.error(f"Indexing failed: {status_data['message']}")
                            break

                        time.sleep(2)

        except Exception as e:
            st.error(f"Error: {str(e)}")


# ----------------------------------------
# CHAT SECTION
# ----------------------------------------

st.header("2️⃣ Chat")

# Show info message but don't block chat
if not st.session_state.indexed:
    st.info(" You can try chatting, but indexing must complete first.")

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

user_input = st.chat_input("Ask a question about the website...")

if user_input:

    # Add user message
    st.session_state.messages.append(
        {"role": "user", "content": user_input}
    )

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Generating answer..."):

            start_time = time.time()

            response = requests.post(
                f"{BACKEND_URL}/chat",
                json={"query": user_input}
            )

            latency = (time.time() - start_time) * 1000

            if response.status_code != 200:
                error_msg = response.json().get("detail", "Chat failed")
                st.error(error_msg)

                st.session_state.messages.append(
                    {"role": "assistant", "content": f"❌ {error_msg}"}
                )
            else:
                result = response.json()

                st.markdown(result["answer"])
                st.caption(f"⏱ Latency: {round(latency, 2)} ms")

                st.session_state.messages.append(
                    {"role": "assistant", "content": result["answer"]}
                )

                with st.expander("Sources"):
                    for source in result["sources"]:
                        st.write(f"- {source}")
