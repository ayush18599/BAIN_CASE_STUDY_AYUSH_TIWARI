import streamlit as st
from rag_chatbot import PrudentialQA, EXAMPLE_QUESTIONS
import time

st.set_page_config(page_title="Prudential 2022 Q&A", page_icon="📊", layout="wide")
st.title("📊 Prudential PLC 2022 Annual Report Q&A")

if "response_cache" not in st.session_state:
    st.session_state.response_cache = {}

if "last_question_time" not in st.session_state:
    st.session_state.last_question_time = 0

with st.sidebar:
    st.header("Example Questions")
    st.info("💡 Click a question to auto-fill it below")
    for i, q in enumerate(EXAMPLE_QUESTIONS, 1):
        if st.button(f"{i}. {q[:45]}...", key=f"example_{i}", use_container_width=True):
            st.session_state.question = q
    
    st.divider()
    st.subheader("ℹ️ Tips")
    st.markdown("""
    - Questions are cached to avoid rate limits
    - Wait ~3 seconds between new questions
    - If rate limited, wait 30 seconds
    """)
    
    if st.session_state.response_cache:
        st.divider()
        st.caption(f"💾 Cached responses: {len(st.session_state.response_cache)}")
        if st.button("Clear Cache"):
            st.session_state.response_cache = {}
            st.rerun()

@st.cache_resource
def get_qa_system():
    qa = PrudentialQA()
    qa.initialize()
    return qa

try:
    with st.spinner("🔄 Initializing Q&A system..."):
        qa = get_qa_system()
    
    question = st.text_input(
        "Ask a question about Prudential's 2022 Annual Report:",
        value=st.session_state.get("question", ""),
        placeholder="e.g., What is Prudential's strategy for growth?"
    )
    
    col1, col2 = st.columns([1, 5])
    with col1:
        ask_button = st.button("🔍 Ask", type="primary", use_container_width=True)
    with col2:
        if st.session_state.last_question_time > 0:
            time_since_last = time.time() - st.session_state.last_question_time
            if time_since_last < 3:
                st.warning(f"⏳ Wait {3 - int(time_since_last)}s before next question to avoid rate limits")
    
    if ask_button and question:
        if question in st.session_state.response_cache:
            st.info("📦 Loaded from cache (instant response)")
            result = st.session_state.response_cache[question]
        else:
            time_since_last = time.time() - st.session_state.last_question_time
            if time_since_last < 3 and st.session_state.last_question_time > 0:
                st.error(f"⚠️ Please wait {3 - int(time_since_last)} more seconds to avoid rate limits")
            else:
                with st.spinner("🤔 Generating answer... (This may take 15-20 seconds)"):
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    status_text.text("Retrieving relevant documents...")
                    progress_bar.progress(25)
                    
                    status_text.text("Sending question to LLM...")
                    progress_bar.progress(50)
                    
                    result = qa.ask(question)
                    
                    progress_bar.progress(100)
                    status_text.text("Complete!")
                    
                    progress_bar.empty()
                    status_text.empty()
                    
                    st.session_state.response_cache[question] = result
                    st.session_state.last_question_time = time.time()
        
        st.divider()
        st.subheader("💡 Answer")
        
        if "Rate limit exceeded" in result["answer"] or "Error:" in result["answer"]:
            st.error(result["answer"])
            st.info("💡 Try again in 30 seconds or ask a different question")
        else:
            st.markdown(result["answer"])
        
        if "question" in st.session_state:
            st.session_state.question = ""

except Exception as e:
    st.error(f"❌ Error: {str(e)}")
    st.info("💡 Try refreshing the page or checking your API key")