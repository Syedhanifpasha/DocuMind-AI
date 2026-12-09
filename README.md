# DocuMind AI — RAG Document Question Answering

DocuMind AI is a local-first document question-answering application. Upload PDF or TXT files, retrieve relevant passages with TF-IDF vector search, and receive answers with source passages and PDF page references.

## Features

- PDF and TXT ingestion with validation and readable-text checks.
- Overlapping text chunking to preserve context.
- Local TF-IDF vectorization and cosine-similarity retrieval (no API key or embedding-model download).
- Grounded extractive answer mode by default.
- Optional local LLM answer generation through Ollama; no hosted API is required.
- Source attribution with filename, page, chunk number, and retrieval score.
- SQLite persistence for indexed chunks and recent question history.
- Streamlit chat interface and automated unit tests.

## Architecture

```text
PDF / TXT
   |
Text extraction (pypdf / UTF-8)
   |
Cleaning + overlapping chunking
   |
TF-IDF vectorization ----> SQLite metadata / chat history
   |
Cosine-similarity retrieval (top-k)
   |
Grounded answer generation
   |                     |
Extractive default       Optional Ollama local LLM
   |
Answer + source passages / page references
   |
Streamlit UI
```

## Technology

| Technology | Purpose |
|---|---|
| Python 3.10+ | Application and processing logic |
| Streamlit | Interactive web interface |
| PyPDF | PDF text extraction |
| scikit-learn | TF-IDF vectors and cosine similarity |
| SQLite | Local document-chunk and chat persistence |
| Ollama (optional) | Local LLM generation |
| Pytest | Unit testing |
| GitHub Actions | Continuous integration |

## Run on Windows

1. Install Python 3.10 or newer from https://www.python.org/downloads/ and enable **Add Python to PATH**.
2. Download or clone this repository.
3. Open PowerShell in the project folder.
4. Create and activate a virtual environment:

   ```powershell
   py -3 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

5. Install dependencies:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

6. Start the application:

   ```powershell
   streamlit run streamlit_app.py
   ```

7. Open the local URL printed in the terminal (normally http://localhost:8501), upload a PDF/TXT, and click **Index uploaded documents**.

If PowerShell blocks environment activation, run `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` and then `.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py`.

## Optional: local LLM generation with Ollama

The default mode is deliberately lightweight and works without an API key. It retrieves relevant document passages and produces a grounded extractive response. For fluent LLM-generated answers, install Ollama from https://ollama.com/download, then run:

```powershell
ollama pull llama3.2:3b
Copy-Item .env.example .env
```

Set `USE_OLLAMA=true` in `.env` and restart Streamlit. The application sends the retrieved passages and question to the local Ollama service. If Ollama is unavailable, it falls back to extractive answering. Use only documents you are permitted to process.

## Run tests

```powershell
python -m pytest -q
```

Tests use small in-memory examples and do not download language models.

## Project structure

```text
DocuMind-AI/
├── .github/workflows/tests.yml
├── app/
│   ├── chunker.py
│   ├── config.py
│   ├── database.py
│   ├── generator.py
│   ├── ingestion.py
│   ├── qa.py
│   └── retriever.py
├── tests/
│   ├── test_chunker.py
│   ├── test_database.py
│   ├── test_qa.py
│   └── test_retriever.py
├── data/uploads/.gitkeep
├── .env.example
├── .gitignore
├── pyproject.toml
├── requirements.txt
├── streamlit_app.py
└── README.md
```

## Important implementation note

The default retriever is a local lexical vector-space baseline (TF-IDF), not a transformer embedding model. The default answerer is extractive and source-grounded. The optional Ollama mode adds local LLM generation. This makes the project runnable without paid APIs, while keeping the retrieval and generation stages explicit and replaceable with dense embeddings/vector databases in a future extension.

## Limitations

- Scanned/image-only PDFs are not OCR-processed.
- PDF extraction quality depends on the source document.
- TF-IDF is lexical retrieval and may miss semantic matches that dense embedding models can find.
- The optional Ollama model requires local disk space and sufficient RAM.
- The application is a portfolio/demo project, not a hosted multi-user production service.

## License

MIT
