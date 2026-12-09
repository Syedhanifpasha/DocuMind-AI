from app.chunker import TextChunk
from app.qa import DocumentQA

def test_question_answering_returns_grounded_source(tmp_path):
    qa = DocumentQA(tmp_path / "qa.db")
    qa.index_chunks([
        TextChunk("The project stores metadata in a SQLite database.", "architecture.txt", 1, 0),
        TextChunk("The user interface is built with Streamlit.", "architecture.txt", 2, 0),
    ])
    result = qa.ask("Which database stores metadata?")
    assert "SQLite" in result["answer"]
    assert result["sources"][0].chunk.source == "architecture.txt"
