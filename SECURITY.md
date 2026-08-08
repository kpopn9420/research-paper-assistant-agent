# Security policy

## Secrets

This repository never stores API keys. Use `OPENAI_API_KEY` through a local
`.env` file or Streamlit Community Cloud Secrets. Both locations are excluded
from version control.

If a key is ever committed, revoke it immediately. Removing it from the latest
commit is not sufficient because it may remain in Git history.

## Uploaded files

Uploaded PDFs are parsed in memory. The application stores extracted text in
the local SQLite database only when the user explicitly confirms ingestion.
Public deployments should use ephemeral storage and avoid confidential papers.

