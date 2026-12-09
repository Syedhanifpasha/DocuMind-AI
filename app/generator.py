"""Grounded extractive answers with optional local Ollama generation."""
import requests
from app.config import USE_OLLAMA, OLLAMA_MODEL, OLLAMA_BASE_URL

def generate_answer(question, retrieved, use_ollama=None):
    if not retrieved:
        return "I couldn't find relevant information in the indexed documents. Try rephrasing the question or uploading a document that covers this topic."
    context = "\n\n".join(
        f"[Source: {item.chunk.source}, page: {item.chunk.page or 'N/A'}]\n{item.chunk.text}"
        for item in retrieved
    )
    enabled = USE_OLLAMA if use_ollama is None else use_ollama
    if enabled:
        try:
            prompt = (
                "Answer the question using only the supplied document context. "
                "If the context does not contain the answer, say so. Do not invent facts. "
                "Keep the answer concise and cite source filenames/pages where possible.\n\n"
                f"CONTEXT:\n{context}\n\nQUESTION: {question}\nANSWER:"
            )
            response = requests.post(
                f"{OLLAMA_BASE_URL.rstrip('/')}/api/generate",
                json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
                timeout=120,
            )
            response.raise_for_status()
            answer = response.json().get("response", "").strip()
            if answer:
                return answer
        except (requests.RequestException, ValueError, KeyError):
            pass
    # Transparent no-model fallback: return the best retrieved evidence, not a fabricated summary.
    return "Based on the most relevant document passages:\n\n" + "\n\n".join(
        f"• {item.chunk.text}" for item in retrieved[:3]
    )

