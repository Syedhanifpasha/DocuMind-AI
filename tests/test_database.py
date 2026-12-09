from app.chunker import TextChunk
from app.database import replace_chunks, load_chunks, save_chat, recent_chats

def test_chunk_and_chat_persistence(tmp_path):
    db = tmp_path / "test.db"
    chunks = [TextChunk("A useful paragraph.", "sample.txt", None, 0)]
    assert replace_chunks(chunks, db) == 1
    loaded = load_chunks(db)
    assert loaded == chunks
    save_chat("What is useful?", "A useful paragraph.", "sample.txt", db)
    history = recent_chats(db_path=db)
    assert history[0]["question"] == "What is useful?"
