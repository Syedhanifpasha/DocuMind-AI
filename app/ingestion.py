"""PDF and plain-text ingestion."""
from pathlib import Path
from pypdf import PdfReader
from app.chunker import TextChunk, split_text
from app.config import CHUNK_SIZE, CHUNK_OVERLAP, MAX_FILE_BYTES
ALLOWED_EXTENSIONS = {".pdf", ".txt"}
def extract_file(filename: str, content: bytes) -> list[TextChunk]:
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS: raise ValueError("Only PDF and TXT files are supported.")
    if not content: raise ValueError("The uploaded file is empty.")
    if len(content) > MAX_FILE_BYTES: raise ValueError("File exceeds the 15 MB upload limit.")
    result: list[TextChunk] = []
    if suffix == ".pdf":
        import io
        reader = PdfReader(io.BytesIO(content))
        if reader.is_encrypted: raise ValueError("Password-protected PDFs are not supported.")
        for page_num, page in enumerate(reader.pages, start=1):
            result.extend(split_text(page.extract_text() or "", filename, page_num, CHUNK_SIZE, CHUNK_OVERLAP))
    else:
        result.extend(split_text(content.decode("utf-8-sig", errors="replace"), filename, None, CHUNK_SIZE, CHUNK_OVERLAP))
    if not result: raise ValueError("No readable text was found. Scanned/image-only PDFs need OCR before upload.")
    return result
