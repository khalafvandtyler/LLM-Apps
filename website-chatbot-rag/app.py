
import streamlit as st

from chatbot.rag_chatbot import RAGChatbot


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Website AI Assistant",
    page_icon="🤖",
    layout="wide"
)


# ==========================================
# INITIALIZE CHATBOT
# ==========================================

@st.cache_resource
def create_chatbot():

    return RAGChatbot()


# Create a separate chatbot conversation per session
if "chatbot" not in st.session_state:

    try:
        st.session_state.chatbot = create_chatbot()

    except Exception as error:
        st.error(f"Initialization failed: {error}")
        st.stop()


chatbot = st.session_state.chatbot


# ==========================================
# SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "indexed" not in st.session_state:
    st.session_state.indexed = False

if "website_url" not in st.session_state:
    st.session_state.website_url = ""


# ==========================================
# HEADER
# ==========================================

st.title("🤖 Website AI Assistant")

st.caption(
    "Ask questions about any supported website "
    "using open-source language models."
)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.header("Knowledge Base")

    website_url = st.text_input(
        "Website URL",
        placeholder="https://example.com"
    )

    if st.button(
        "Index Website",
        use_container_width=True
    ):

        if not website_url.strip():

            st.error("Enter a website URL.")

        else:

            try:

                with st.spinner(
                    "Crawling and indexing website..."
                ):

                    result = chatbot.index_website(
                        website_url.strip()
                    )

                st.session_state.indexed = True

                st.session_state.website_url = website_url.strip()

                st.session_state.messages = []

                st.success("Website indexed successfully!")

                st.metric(
                    "Pages extracted",
                    result["pages"]
                )

                st.metric(
                    "Text chunks created",
                    result["chunks"]
                )

            except Exception as error:

                st.error(str(error))

    st.divider()

    st.subheader("Model Information")

    st.write("**LLM:** Llama 3.1 8B")

    st.write("**Embeddings:** BGE Small EN")

    st.write("**Vector database:** FAISS")

    st.write("**Runtime:** Ollama")

    st.divider()

    if st.button(
        "Clear Conversation",
        use_container_width=True
    ):

        st.session_state.messages = []
        chatbot.history = []

        st.rerun()


# ==========================================
# MAIN CHAT INTERFACE
# ==========================================

if st.session_state.indexed:

    st.success(
        f"Knowledge base active: {st.session_state.website_url}"
    )

    st.divider()

    # Display previous messages
    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            if message.get("sources"):

                with st.expander("Sources"):

                    for source in message["sources"]:

                        st.markdown(
                            f"- [{source}]({source})"
                        )

    # User input
    question = st.chat_input(
        "Ask a question about this website..."
    )

    if question:

        # Display user question
        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        # Generate chatbot response
        with st.chat_message("assistant"):

            with st.spinner(
                "Searching website and generating answer..."
            ):

                try:

                    result = chatbot.ask(question)

                    answer = result["answer"]

                    sources = result["sources"]

                    st.markdown(answer)

                    if sources:

                        with st.expander(
                            "View sources"
                        ):

                            for source in sources:

                                st.markdown(
                                    f"- [{source}]({source})"
                                )

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources
                    })

                except Exception as error:

                    st.error(
                        f"Error generating answer: {error}"
                    )

else:

    st.info(
        "Enter a website URL in the sidebar and "
        "click 'Index Website' to get started."
    )

    st.markdown(
        """
        ### What can this chatbot do?

        - Extract information from websites.
        - Understand natural-language questions.
        - Search relevant website content.
        - Generate answers using local LLMs.
        - Provide source URLs for its answers.
        """
    )
