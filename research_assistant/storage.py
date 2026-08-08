from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterable
from pathlib import Path

from .domain import Chunk, Paper


class PaperStore:
    """SQLite is the single source of truth for papers and their text chunks."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def _initialize(self) -> None:
        with self.connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS papers (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    abstract TEXT NOT NULL DEFAULT '',
                    source TEXT NOT NULL,
                    source_url TEXT NOT NULL DEFAULT '',
                    authors_json TEXT NOT NULL DEFAULT '[]',
                    published_at TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS chunks (
                    id TEXT PRIMARY KEY,
                    paper_id TEXT NOT NULL REFERENCES papers(id) ON DELETE CASCADE,
                    page INTEGER NOT NULL,
                    section TEXT NOT NULL DEFAULT '',
                    content TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_chunks_paper_id ON chunks(paper_id);
                """
            )

    def upsert_paper(self, paper: Paper, chunks: Iterable[Chunk]) -> None:
        """Replace paper metadata and chunks together in one transaction."""
        rows = list(chunks)
        if any(chunk.paper_id != paper.id for chunk in rows):
            raise ValueError("Every chunk must belong to the supplied paper")

        with self.connect() as connection:
            connection.execute(
                """
                INSERT INTO papers
                    (id, title, abstract, source, source_url, authors_json, published_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    title=excluded.title,
                    abstract=excluded.abstract,
                    source=excluded.source,
                    source_url=excluded.source_url,
                    authors_json=excluded.authors_json,
                    published_at=excluded.published_at
                """,
                (
                    paper.id,
                    paper.title,
                    paper.abstract,
                    paper.source,
                    paper.source_url,
                    json.dumps(paper.authors, ensure_ascii=False),
                    paper.published_at,
                ),
            )
            connection.execute("DELETE FROM chunks WHERE paper_id = ?", (paper.id,))
            connection.executemany(
                """
                INSERT INTO chunks (id, paper_id, page, section, content)
                VALUES (?, ?, ?, ?, ?)
                """,
                [(c.id, c.paper_id, c.page, c.section, c.content) for c in rows],
            )

    def delete_paper(self, paper_id: str) -> None:
        with self.connect() as connection:
            connection.execute("DELETE FROM papers WHERE id = ?", (paper_id,))

    def get_paper(self, paper_id: str) -> Paper | None:
        with self.connect() as connection:
            row = connection.execute("SELECT * FROM papers WHERE id = ?", (paper_id,)).fetchone()
        return self._paper_from_row(row) if row else None

    def list_papers(self) -> list[Paper]:
        with self.connect() as connection:
            rows = connection.execute(
                "SELECT * FROM papers ORDER BY published_at DESC, title COLLATE NOCASE"
            ).fetchall()
        return [self._paper_from_row(row) for row in rows]

    def list_chunks(self, paper_id: str | None = None) -> list[Chunk]:
        query = "SELECT * FROM chunks"
        parameters: tuple[str, ...] = ()
        if paper_id:
            query += " WHERE paper_id = ?"
            parameters = (paper_id,)
        query += " ORDER BY paper_id, page, id"
        with self.connect() as connection:
            rows = connection.execute(query, parameters).fetchall()
        return [
            Chunk(
                id=row["id"],
                paper_id=row["paper_id"],
                page=row["page"],
                section=row["section"],
                content=row["content"],
            )
            for row in rows
        ]

    def count(self) -> tuple[int, int]:
        with self.connect() as connection:
            papers = connection.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
            chunks = connection.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
        return papers, chunks

    @staticmethod
    def _paper_from_row(row: sqlite3.Row) -> Paper:
        return Paper(
            id=row["id"],
            title=row["title"],
            abstract=row["abstract"],
            source=row["source"],
            source_url=row["source_url"],
            authors=tuple(json.loads(row["authors_json"])),
            published_at=row["published_at"],
        )

