"""Streamlit front end for DocuMind AI."""
import streamlit as st
from app.config import TOP_K
from app.database import recent_chats
from app.ingestion import extract_file
from app.qa import DocumentQA

st.set_page_config(page_title="DocuMind AI", page_icon="📚", layout="wide")
st.title("📚 DocuMind AI")
st.caption("Ask questions about your PDFs and text files. Answers are grounded in retrieved document passages.")
@st.cache_resource
def get_qa():
    return DocumentQA()

qa = get_qa()
with st.sidebar:
    st.header("Document library")
    uploads = st.file_uploader("Upload PDF or TXT files", type=["pdf", "txt"], accept_multiple_files=True)
    if st.button("Index uploaded documents", type="primary", disabled=not uploads):
        chunks = []
        errors = []
        for file in uploads or []:
            try:
                chunks.extend(extract_file(file.name, file.getvalue()))
            except Exception as exc:
                errors.append(f"{file.name}: {exc}")
        if chunks:
            try:
                count = qa.index_chunks(chunks)
                st.success(f"Indexed {count} text chunks from {len(uploads)} file(s).")
                st.session_state.messages = []
            except Exception as exc:
                st.error(str(exc))
        for error in errors:
            st.warning(error)
    st.metric("Indexed chunks", qa.indexed_count)
    use_ollama = st.toggle("Use local Ollama LLM", value=False, help="Requires Ollama running locally and the configured model downloaded.")
    top_k = st.slider("Retrieved passages", min_value=1, max_value=10, value=TOP_K)

if "messages" not in st.session_state:
    st.session_state.messages = []
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("sources"):
            with st.expander("Sources"):
                for source in message["sources"]:
                    page = source.chunk.page or "N/A"
                    st.caption(f"{source.chunk.source} · page {page} · chunk {source.chunk.chunk_index + 1} · relevance {source.score:.3f}")
question = st.chat_input("Ask a question about your indexed documents…", disabled=qa.indexed_count == 0)
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Searching your documents…"):
            try:
                result = qa.ask(question, top_k=top_k, use_ollama=use_ollama)
                st.markdown(result["answer"])
                sources = result["sources"]
                if sources:
                    with st.expander("Sources used"):
                        for source in sources:
                            st.caption(f"{source.chunk.source} · page {source.chunk.page or 'N/A'} · chunk {source.chunk.chunk_index + 1} · relevance {source.score:.3f}")
                st.session_state.messages.append({"role": "assistant", "content": result["answer"], "sources": sources})
            except Exception as exc:
                st.error(f"Could not answer: {exc}")
st.divider()
with st.expander("Recent saved questions"):
    history = recent_chats(10)
    if not history:
        st.caption("No questions saved yet.")
    for item in history:
        st.markdown(f"**{item['question']}**")
        st.write(item["answer"])
        st.caption(item["created_at"])
