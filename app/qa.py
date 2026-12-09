"""Question-answering orchestration."""
from app.database import load_chunks, replace_chunks, save_chat
from app.generator import generate_answer
from app.retriever import LocalRetriever

class DocumentQA:
    def __init__(self, db_path=None):
        self.db_path = db_path
        self.retriever = LocalRetriever()
        self.indexed_count = 0
        self._load_saved_index()

    def _load_saved_index(self):
        chunks = load_chunks(self.db_path)
        if chunks:
            self.retriever.fit(chunks)
            self.indexed_count = len(chunks)

    def index_chunks(self, chunks):
        if not chunks:
            raise ValueError("No document text was extracted.")
        replace_chunks(chunks, self.db_path)
        self.retriever.fit(chunks)
        self.indexed_count = len(chunks)
        return self.indexed_count

    def ask(self, question, top_k=5, use_ollama=None):
        if self.retriever.matrix is None:
            raise RuntimeError("No documents are indexed. Upload and index a document first.")
        matches = self.retriever.search(question, top_k=top_k)
        answer = generate_answer(question, matches, use_ollama=use_ollama)
        sources = "\n".join(
            f"{m.chunk.source} | page {m.chunk.page or 'N/A'} | chunk {m.chunk.chunk_index + 1} | score {m.score:.3f}"
            for m in matches
        )
        save_chat(question, answer, sources, self.db_path)
        return {"answer": answer, "sources": matches}
