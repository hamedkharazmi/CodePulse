import streamlit as st
import asyncio
from dotenv import load_dotenv

from src.search.search_engine import SearchEngine
from src.agent.codepulse_agent import CodePulseAgent
from src.logs.logger import codepulse_logger


# --- Initialization ---
@st.cache_resource
def initialize_agent():
    load_dotenv()

    st.write("🔄 Initializing commit search engine...")
    engine = SearchEngine()

    st.write("🤖 Initializing CodePulse agent...")
    agent = CodePulseAgent(engine)

    return agent


agent = initialize_agent()

# --- Streamlit UI ---
st.set_page_config(
    page_title="CodePulse – Change Impact Agent",
    page_icon="🧠",
    layout="centered"
)

st.title("🧠 CodePulse")
st.caption("Ask questions about code changes, impact, and risk")

# Chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input
if prompt := st.chat_input("Ask about a code change..."):
    # User message
    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )
    with st.chat_message("user"):
        st.markdown(prompt)

    # Assistant response
    with st.chat_message("assistant"):
        with st.spinner("Analyzing commits..."):
            # Log interaction start
            with codepulse_logger.log_interaction(agent, prompt, "streamlit"):
                answer = asyncio.run(agent.run(prompt))
                st.markdown(answer)

    # Save assistant message
    st.session_state.messages.append(
        {"role": "assistant", "content": answer}
    )
