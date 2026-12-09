"""Local TF-IDF vector-space retrieval without API keys or model downloads."""
from dataclasses import dataclass
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from app.chunker import TextChunk
@dataclass(frozen=True)
class RetrievedChunk:
    chunk: TextChunk
    score: float
class LocalRetriever:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
        self.chunks: list[TextChunk] = []
        self.matrix = None
    def fit(self, chunks: list[TextChunk]) -> None:
        if not chunks: raise ValueError("Add at least one non-empty document before indexing.")
        self.chunks = chunks
        self.matrix = self.vectorizer.fit_transform([c.text for c in chunks])
    def search(self, question: str, top_k: int = 5) -> list[RetrievedChunk]:
        if self.matrix is None: raise RuntimeError("The document index is empty.")
        if not (question or "").strip(): return []
        scores = cosine_similarity(self.vectorizer.transform([question.strip()]), self.matrix).ravel()
        ranked = scores.argsort()[::-1][:max(1, top_k)]
        return [RetrievedChunk(self.chunks[i], float(scores[i])) for i in ranked if scores[i] > 0]
