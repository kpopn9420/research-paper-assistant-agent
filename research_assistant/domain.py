from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class Chunk:
    id: str
    paper_id: str
    page: int
    section: str
    content: str


@dataclass(frozen=True, slots=True)
class Paper:
    id: str
    title: str
    abstract: str
    source: str
    source_url: str = ""
    authors: tuple[str, ...] = field(default_factory=tuple)
    published_at: str = ""


@dataclass(frozen=True, slots=True)
class SearchResult:
    paper: Paper
    chunk: Chunk
    score: float

    @property
    def citation(self) -> str:
        return f"[{self.paper.title}, p.{self.chunk.page}]"

