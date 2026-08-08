# Research Paper Assistant Agent

A portfolio-ready academic research assistant built with Streamlit and LangGraph. It searches a
local evidence collection, ingests complete PDFs, queries arXiv, and compares papers with page-level
citations. The public demo works without a paid API; OpenAI-powered synthesis is optional.

> This repository is a security-focused reconstruction of a graduate LLM course project. The
> original prototype proved the concept; this version makes the workflow reproducible, testable,
> explainable, and safe to publish.

## What it demonstrates

- A real, bounded LangGraph workflow used by every UI action
- One-click Traditional Chinese / English interface with bilingual query expansion
- Curated example questions that help first-time visitors discover the Agent's capabilities
- A 30-paper starter library spanning agents, RAG, NLP, vision, embedded AI, and AI safety
- Full-PDF parsing with page-aware, overlapping evidence chunks
- Zero-cost hybrid word and character TF-IDF retrieval
- Evidence-grounded comparison with exact page citations
- Transactional paper/chunk lifecycle in a single SQLite source of truth
- Optional OpenAI synthesis through server-side environment variables
- A Streamlit UI designed for a public portfolio demo

## Architecture

```mermaid
flowchart LR
    U[User] --> P[Planner]
    P -->|search| R[Internal retrieval]
    P -->|latest| A[arXiv tool]
    P -->|compare| C[Evidence comparison]
    R --> S[Grounded synthesis]
    A --> S
    C --> S
    S --> O[Answer + trace + citations]
    DB[(SQLite papers + chunks)] --> R
    DB --> C
```

SQLite is intentionally the single source of truth. This removes the synchronization bug in the
prototype, where deleting a paper from SQLite could leave its vector entry behind.

## Run locally

Python 3.11 or 3.12 is recommended.

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
pip install -e ".[dev]"
streamlit run app.py
```

On Windows, clone the repository to a reasonably short path. Very deep paths can exceed the
legacy path-length limit while installing Streamlit's bundled examples.

Demo mode needs no key. To enable optional Live AI synthesis:

```bash
copy .env.example .env
```

Then set `APP_MODE=live`, `OPENAI_MODEL`, and `OPENAI_API_KEY` in `.env`. Never commit `.env`.

## Deploy on Streamlit Community Cloud

1. Fork or clone this repository to GitHub.
2. Create a Streamlit Community Cloud app with `app.py` as the entrypoint.
3. Keep `APP_MODE=demo` for a free, deterministic portfolio demo.
4. Optional: add `OPENAI_API_KEY`, `OPENAI_MODEL`, and `APP_MODE="live"` in Streamlit Secrets.

The application limits Live AI to five requests per browser session. Also configure an API project
budget and rate limits before enabling a public shared key.

## Privacy and limitations

- Public hosting uses ephemeral storage; uploaded papers may disappear after a restart.
- Do not upload confidential, private, or restricted documents to a public deployment.
- Image-only scanned PDFs need OCR, which is not included in this version.
- Demo retrieval is local and zero-cost. Live AI output is still constrained to retrieved evidence.

## Tests

```bash
ruff check .
pytest -q
```

## Tech stack

Python · Streamlit · LangGraph · SQLite · scikit-learn · PyMuPDF · arXiv · OpenAI (optional)

## License

MIT
