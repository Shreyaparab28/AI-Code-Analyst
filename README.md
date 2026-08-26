```markdown
# AI Code Analyst

**AI-powered codebase navigation and question-answering system**

AI Code Analyst lets you point it at any GitHub repository, index the source code, and ask natural-language questions about how the code works. Answers are grounded in the actual repository through a Retrieval-Augmented Generation (RAG) pipeline and include exact file paths and line ranges so you can jump straight to the implementation.

```
GitHub Repository
       │
       ▼
Repository Ingestion
       │
       ▼
Source Code Parsing
       │
       ▼
Code Chunking
       │
       ▼
Embeddings
       │
       ▼
Vector Search
       │
       ▼
Hybrid Retrieval + Reranking
       │
       ▼
Relevant Code
       │
       ▼
LLM
       │
       ▼
Answer + Source Locations
```

---

## What This Project Does

Provide a repository such as:

```
https://github.com/fastapi/fastapi.git
```

and ask:

> Where are path operation decorators registered in FastAPI?

The system analyzes the repository and returns an answer grounded in the source code, for example:

```
=== Short Answer ===

FastAPI registers path operations through its routing system,
primarily using APIRouter and add_api_route.

=== Exact Slices ===

fastapi/routing.py:676-715
```

The exact answer and line numbers depend on the repository version and the retrieved context.

---

## Key Goals

The primary goal is to answer questions about **any supported GitHub codebase** using the actual source, rather than relying only on the model’s general programming knowledge.

Typical questions the system should handle:

- How does authentication work?
- Where is the database connection created?
- Where are API routes registered?
- Which function handles file uploads?
- What happens when this endpoint is called?
- Where does this application handle retries?
- Which functions call this method?
- Where does Black decide to split long argument lists?

Every answer should be connected to the real repository source.

---

## Core Features

### GitHub Repository Ingestion

Accepts a GitHub repository URL and creates a local indexed copy. A specific branch can be supplied (`master`, `canary`, etc.).

### Source Code Parsing

Tree-sitter-based parsing with Python source extraction preserves structural information (classes, functions, methods, decorators, etc.) instead of treating the repository as plain text.

### Code Chunking

Large files are split into smaller, metadata-rich chunks:

| Field        | Example                  |
|--------------|--------------------------|
| Repository ID| …                        |
| File path    | `fastapi/routing.py`     |
| Start / End  | `676` – `715`            |
| Symbol       | `add_api_route`          |
| Language     | Python                   |
| Source       | actual code snippet      |

### Semantic Search

Embeddings enable conceptual retrieval. A question such as “Where are routes registered?” can surface code related to `add_api_route`, `api_route`, `include_router`, `APIRouter`, and `FastAPI` even when the exact names are not in the query.

### Hybrid Retrieval & Reranking

Combines multiple signals:

- Semantic similarity
- Keyword matching
- File-path filtering
- Symbol relevance

A reranker then selects the most relevant chunks for the LLM.

### Exact Source Locations

Answers include precise evidence:

```
fastapi/routing.py:676-715
```

so the result is easy to verify.

---

## Architecture

```
                    User
                     │
                     ▼
              FastAPI API
                     │
          ┌──────────┴──────────┐
          │                     │
          ▼                     ▼
     Repository             Question
      Ingestion                 │
          │                     ▼
          ▼                Retrieval
       Git Clone                │
          │              ┌──────┴──────┐
          ▼              │             │
       Filtering      Vector Search   Keywords
          │              │             │
          ▼              └──────┬──────┘
       Parsing                  │
          │                     ▼
          ▼                  Reranking
       Chunking                  │
          │                     ▼
          ▼                Relevant Code
      Embeddings                │
          │                     ▼
          ▼                     LLM
     Vector Index               │
                                ▼
                           Final Answer
                                │
                                ▼
                       Source File + Lines
```

---

## Project Structure

```
ai-code-analyst/
│
├── src/
│   ├── api/
│   │   ├── main.py
│   │   └── routers/
│   │       ├── files.py
│   │       ├── index.py
│   │       ├── ingest_ask.py
│   │       ├── qa.py
│   │       ├── qa_structured.py
│   │       ├── search.py
│   │       └── upload.py
│   │
│   ├── db/
│   │   ├── models.py
│   │   └── session.py
│   │
│   ├── indexer/
│   │   ├── chunker.py
│   │   ├── symbol_index.py
│   │   └── vector_index.py
│   │
│   ├── ingestor/
│   │   ├── file_filter.py
│   │   └── git_client.py
│   │
│   ├── llm/
│   │   ├── answer_orchestrator.py
│   │   ├── local_llm.py
│   │   └── prompt_templates.py
│   │
│   ├── mini/
│   │   ├── step1_parse.py
│   │   ├── step2_chunk.py
│   │   ├── step3_embed.py
│   │   └── step4_search.py
│   │
│   ├── parser/
│   │   ├── python_extractor.py
│   │   └── tree_sitter_driver.py
│   │
│   ├── retriever/
│   │   ├── hybrid.py
│   │   └── rerank.py
│   │
│   ├── app.py
│   └── config.py
│
├── out/
├── .env
├── .gitignore
├── Dockerfile
├── README.md
├── aca.db
├── fix_repo.py
├── ingest-and-ask.ps1
├── one-shot-fastapi-decorators.ps1
├── poetry.lock
├── pyproject.toml
└── verify-fastapi-decorators.ps1
```

### Directory Overview

| Path | Responsibility |
|------|----------------|
| `src/api/` | FastAPI routes (repos, index, search, QA, structured QA, upload) |
| `src/db/` | SQLAlchemy models and session (SQLite for local development) |
| `src/ingestor/` | Git clone, branch selection, file filtering |
| `src/parser/` | Tree-sitter driver + Python symbol extraction |
| `src/indexer/` | Chunking, symbol index, vector index |
| `src/retriever/` | Hybrid search + reranking |
| `src/llm/` | Answer orchestration, local LLM, prompt templates |
| `src/mini/` | Simplified parse → chunk → embed → search pipeline for experimentation |

---

## Requirements

- Python 3.11+
- Git
- Poetry
- PowerShell (for the convenience scripts)

---

## Installation

```bash
cd ai-code-analyst
poetry install
poetry run python --version   # should report 3.11+
```

### Environment Variables

Create a `.env` file (never commit secrets):

```env
DATABASE_URL=sqlite:///./aca.db
```

Additional variables required by the LLM layer are defined in `src/config.py` and `src/llm/local_llm.py`. A purely local LLM needs no external API key.

---

## Starting the Application

```bash
poetry run uvicorn src.app:app --reload --host 127.0.0.1 --port 8000
```

- API: http://127.0.0.1:8000  
- Swagger UI: http://127.0.0.1:8000/docs  
- OpenAPI: http://127.0.0.1:8000/openapi.json  

---

## End-to-End Workflow

The primary testing script is `ingest-and-ask.ps1`. It performs:

```
Create Repository → Index Repository → Ask Question → Display Answer + Exact Slices
```

### Basic Example

1. Start the API (see above).
2. In another terminal:

```powershell
.\ingest-and-ask.ps1 `
  -GitUrl "https://github.com/fastapi/fastapi.git" `
  -Branch "master" `
  -Question "Where are path operation decorators registered in FastAPI?"
```

Example output:

```
[INGEST] repo_id=23
[INDEX] ok | files=1184

=== Short Answer ===

FastAPI registers path operations through its routing system.

=== Exact Slices ===

fastapi/routing.py:676-715
```

### Targeted Retrieval

For harder questions, narrow the search space:

```powershell
.\ingest-and-ask.ps1 `
  -GitUrl "https://github.com/fastapi/fastapi.git" `
  -Branch "master" `
  -Question "Where are path operation decorators registered in FastAPI?" `
  -Only @("fastapi/routing.py", "fastapi/applications.py") `
  -KeywordsAny @(
    "def add_api_route(",
    "def api_route(",
    "def get(",
    "def post(",
    "class APIRouter",
    "class FastAPI"
  ) `
  -TopK 8
```

### Useful Parameters

| Parameter       | Purpose |
|-----------------|---------|
| `-Only`         | Restrict retrieval to the listed paths/globs |
| `-Exclude`      | Drop paths (e.g. `tests/**`, `docs/**`) |
| `-KeywordsAny`  | Extra retrieval hints (function/class names, etc.) |
| `-TopK`         | Number of chunks passed to the LLM (default ~8) |
| `-ForceReindex` | Force a full re-index of the repository |

### Another Example: Black

```powershell
.\ingest-and-ask.ps1 `
  -GitUrl "https://github.com/psf/black.git" `
  -Question "Where does Black decide to split long argument lists?" `
  -Only @("src/black/linegen.py", "src/black/lines.py") `
  -KeywordsAny @(
    "right_hand_split",
    "_first_right_hand_split",
    "is_line_short_enough",
    "can_be_split",
    "generate_trailers_to_omit",
    "bracket"
  ) `
  -TopK 8
```

---

## API Workflow

Typical sequence:

```
POST /repos
POST /repos/{repo_id}/index
POST /qa                 # or /qa/structured
```

### Question-Answering Request (conceptual)

```json
{
  "repo_id": 23,
  "question": "Where are path operation decorators registered?",
  "top_k": 8,
  "only": ["fastapi/routing.py", "fastapi/applications.py"],
  "keywords_any": ["add_api_route", "api_route", "APIRouter"]
}
```

### Structured Response (conceptual)

```json
{
  "short_answer": "FastAPI registers path operations through APIRouter.",
  "modules": [
    {
      "path": "fastapi/routing.py",
      "start_line": 676,
      "end_line": 715
    }
  ]
}
```

Debug endpoints:

- `POST /qa/raw` – raw retrieval results
- `POST /qa/debug` – richer retrieval diagnostics

Full schemas are available in the Swagger UI.

---

## Retrieval Debugging Strategy

When an answer is wrong, inspect the pipeline in this order:

1. Was the repository indexed?
2. Were the correct files included?
3. Were relevant functions/classes parsed?
4. Were useful chunks created?
5. Did vector search find the right chunks?
6. Did keyword filtering remove useful chunks?
7. Did reranking select the right chunks?
8. Did the LLM correctly use the retrieved context?

Separating retrieval from generation makes diagnosis much faster.

---

## Development Commands

```bash
# Run the application
poetry run uvicorn src.app:app --reload

# Tests
poetry run pytest

# Format
poetry run black .

# Lint
poetry run ruff check .

# Type checking
poetry run mypy src
```

---

## Docker

```bash
docker build -t ai-code-analyst .
docker run -p 8000:8000 ai-code-analyst
```

External services such as Qdrant (if used) must be configured separately.

---

## Security Notes

Repositories are **untrusted input**. The application may:

- Clone repositories
- Read files
- Parse source code
- Generate embeddings
- Search source code
- Generate answers

It must **not** automatically execute code from an ingested repository (`setup.py`, `package.json` scripts, Makefiles, shell scripts, build scripts, etc.) unless explicitly required and trusted.

Never store API keys in source code. Never commit a `.env` that contains secrets.

---

## Current Limitations

- **Retrieval accuracy** – occasionally surfaces related helpers or callers instead of the exact decision point. Improving code-aware chunking, symbol extraction, and hybrid search is an active goal.
- **LLM structured output** – the model may occasionally fail to produce valid JSON; the system falls back to a best-effort answer.
- **Line ranges** – refer to the version that was indexed. Re-index after the repository changes.
- **Large repositories** – require more memory, disk, and time; incremental indexing and better filtering are future work.

---

## Roadmap

| Phase | Focus |
|-------|-------|
| **1 – Core RAG** | Ingestion, indexing, chunking, embeddings, vector search, QA, structured answers, source line ranges |
| **2 – Retrieval Quality** | Code-aware chunking, richer symbol extraction, improved hybrid search & reranking, query expansion |
| **3 – Code Intelligence** | Call graphs, import graphs, inheritance, cross-file reasoning, architecture analysis |
| **4 – User Interface** | Web frontend, repository dashboard, chat, file tree, syntax highlighting, clickable source locations, conversation history |
| **5 – Production** | Persistent vector DB, background/incremental indexing, auth, multi-user support, cloud deployment, monitoring, rate limiting |

---

## Technology Stack

**Backend**  
Python 3.11 · FastAPI · Pydantic · SQLAlchemy

**Repository Processing**  
GitPython · Tree-sitter · tree-sitter-python

**AI / Retrieval**  
Sentence Transformers · Transformers · Qdrant · NumPy · RapidFuzz

**LLM**  
Local / configurable LLM layer · Prompt templates · RAG orchestration

**Development**  
Poetry · Pytest · Black · Ruff · Mypy · Docker · PowerShell

Dependencies are declared in `pyproject.toml` and installed with `poetry install`.

---

## Troubleshooting

| Problem | Suggested fix |
|---------|---------------|
| PowerShell does not recognize the script | `cd` to the project root and ensure the file exists. If execution is blocked: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned -Force` |
| API not reachable | Confirm the server is running on `127.0.0.1:8000` and open `/docs` |
| Indexing fails | Check Git installation, URL, branch name, network, disk space, and the Poetry environment |
| Answers too broad | Use `-Only` and `-KeywordsAny`; reduce `-TopK` |
| Answers missing important code | Increase `-TopK` (16–20) and add relevant keywords |
| LLM answer incorrect | First inspect retrieval with `/qa/raw` or `/qa/debug`. If the right code is missing, the problem is upstream of the LLM |

---

## Design Principles

1. **Ground answers in source code** – prefer retrieved repository context over generic model knowledge.
2. **Return evidence** – every answer should include file path + start/end line when possible.
3. **Separate retrieval from generation** – make it easy to debug each stage independently.
4. **Repository-agnostic** – FastAPI and Black are test cases; the system should work on any supported GitHub repository.

---

## Contributing

Keep responsibilities cleanly separated:

- Ingestion → `src/ingestor/`
- Parsing → `src/parser/`
- Chunking & indexing → `src/indexer/`
- Retrieval → `src/retriever/`
- LLM → `src/llm/`
- API → `src/api/`

Avoid putting parsing, retrieval, or LLM logic directly inside API routes.

---

## License

Choose and add an appropriate open-source license (e.g. MIT) before public distribution.

---

## Summary

```
GitHub URL
    │
    ▼
Clone Repository
    │
    ▼
Parse Code
    │
    ▼
Chunk Code
    │
    ▼
Create Embeddings
    │
    ▼
Index Repository
    │
    ▼
Question
    │
    ▼
Retrieve Code
    │
    ▼
Rerank
    │
    ▼
LLM
    │
    ▼
Grounded Answer
    │
    ▼
File + Exact Line Range
```

**Give AI Code Analyst any GitHub repository, ask a question about the code, and receive a useful answer that points back to the exact source responsible for that behavior.**
```
