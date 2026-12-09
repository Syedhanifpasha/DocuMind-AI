from app.chunker import clean_text, split_text

def test_clean_text_removes_extra_whitespace():
    assert clean_text("  hello\n world\x00 ") == "hello world"

def test_split_text_keeps_source_and_page():
    chunks = split_text("word " * 100, "guide.pdf", 2, chunk_size=80, overlap=10)
    assert len(chunks) > 1
    assert all(c.source == "guide.pdf" and c.page == 2 for c in chunks)
    assert [c.chunk_index for c in chunks] == list(range(len(chunks)))

def test_empty_text_returns_no_chunks():
    assert split_text("  ", "empty.txt") == []
