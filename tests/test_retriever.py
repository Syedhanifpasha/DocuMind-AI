import pytest
from app.chunker import TextChunk
from app.retriever import LocalRetriever

def test_retrieval_ranks_relevant_passage():
    chunks = [
        TextChunk("Python is a programming language used for data science.", "a.txt", None, 0),
        TextChunk("The capital of France is Paris.", "b.txt", None, 0),
    ]
    retriever = LocalRetriever()
    retriever.fit(chunks)
    results = retriever.search("Python data science")
    assert results
    assert results[0].chunk.source == "a.txt"

def test_empty_index_is_rejected():
    with pytest.raises(ValueError):
        LocalRetriever().fit([])
