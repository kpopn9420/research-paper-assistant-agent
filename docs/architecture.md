# Architecture decisions

## 1. Secrets are runtime configuration

`OPENAI_API_KEY` is read from the environment or Streamlit Secrets. Demo mode never instantiates an
OpenAI client. This lets reviewers run the project without receiving an API key.

## 2. One database owns the lifecycle

The prototype used SQLite for metadata and ChromaDB for vectors, but some UI deletion paths only
updated SQLite. The public version stores paper metadata and page chunks together in SQLite and
computes its zero-cost retrieval index from that canonical data.

## 3. The UI cannot bypass the Agent

Search, arXiv discovery, and comparison all invoke `ResearchAgent.run()`. LangGraph records the
planner decision, tool result, and synthesis mode as an inspectable trace.

## 4. Evidence comes before prose

PDFs are parsed across all pages. Each chunk carries a paper ID, page number, section label, and
content. Comparison first retrieves evidence for both selected paper IDs; synthesis occurs only
after that evidence exists.

## 5. Public demo and Live AI are separate modes

Demo mode is deterministic, free, and suitable for a portfolio. Live mode adds optional model-based
synthesis but preserves citations and enforces a small per-session request limit.

