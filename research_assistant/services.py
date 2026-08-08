from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

from .domain import Chunk, Paper, SearchResult
from .retrieval import HybridRetriever
from .storage import PaperStore


@dataclass(frozen=True, slots=True)
class Comparison:
    markdown: str
    evidence: tuple[SearchResult, ...]


class PaperServices:
    def __init__(self, store: PaperStore):
        self.store = store
        self.retriever = HybridRetriever(store)

    def search(self, query: str, limit: int = 5) -> list[SearchResult]:
        return self.retriever.search(query, limit=limit)

    def compare(
        self,
        first_id: str,
        second_id: str,
        focus: str = "",
        language: str = "en",
    ) -> Comparison:
        first = self.store.get_paper(first_id)
        second = self.store.get_paper(second_id)
        if first is None or second is None:
            raise ValueError("Both selected papers must exist")
        if first.id == second.id:
            raise ValueError("Choose two different papers")

        query = focus.strip() or "research goal method evaluation contribution limitation result"
        first_hits = self.retriever.search(query, limit=2, paper_ids={first_id})
        second_hits = self.retriever.search(query, limit=2, paper_ids={second_id})
        evidence = tuple(first_hits + second_hits)
        first_quote = _excerpt(first_hits[0].chunk.content if first_hits else first.abstract)
        second_quote = _excerpt(second_hits[0].chunk.content if second_hits else second.abstract)
        first_page = first_hits[0].chunk.page if first_hits else 1
        second_page = second_hits[0].chunk.page if second_hits else 1
        if language == "zh-TW":
            markdown = f"""
### 具證據依據的論文比較

| 比較面向 | {first.title} | {second.title} |
|---|---|---|
| 研究焦點 | {first.abstract} | {second.abstract} |
| 檢索證據 | {first_quote} **[{first.title}，第 {first_page} 頁]** | {second_quote} **[{second.title}，第 {second_page} 頁]** |
| 資料來源 | {first.source} | {second.source} |

**分析說明：** 表格會區分論文原文證據與分析者的解讀。Live AI 模式可以擴充分析，
但仍必須保留以上頁碼引用。
""".strip()
        else:
            markdown = f"""
### Evidence-grounded comparison

| Dimension | {first.title} | {second.title} |
|---|---|---|
| Stated focus | {first.abstract} | {second.abstract} |
| Retrieved evidence | {first_quote} **[{first.title}, p.{first_page}]** | {second_quote} **[{second.title}, p.{second_page}]** |
| Source | {first.source} | {second.source} |

**Interpretation:** The table separates text found in the documents from analyst interpretation. A
Live AI model may expand the analysis, but it must retain the page citations above.
""".strip()
        return Comparison(markdown=markdown, evidence=evidence)

    def fetch_arxiv(self, query: str, limit: int = 5) -> list[Paper]:
        import arxiv

        client = arxiv.Client(page_size=limit, delay_seconds=3, num_retries=2)
        search = arxiv.Search(
            query=query,
            max_results=min(max(limit, 1), 10),
            sort_by=arxiv.SortCriterion.SubmittedDate,
        )
        papers: list[Paper] = []
        for result in client.results(search):
            arxiv_id = result.get_short_id().split("v", 1)[0]
            paper = Paper(
                id=f"arxiv-{arxiv_id}",
                title=result.title.strip(),
                abstract=re.sub(r"\s+", " ", result.summary).strip(),
                source="arxiv",
                source_url=result.entry_id,
                authors=tuple(author.name for author in result.authors),
                published_at=result.published.date().isoformat(),
            )
            chunk = Chunk(
                id=f"{paper.id}-abstract",
                paper_id=paper.id,
                page=1,
                section="Abstract",
                content=paper.abstract,
            )
            self.store.upsert_paper(paper, [chunk])
            papers.append(paper)
        return papers


def stable_upload_id(filename: str, content: bytes) -> str:
    digest = hashlib.sha256(filename.encode("utf-8") + content).hexdigest()[:16]
    return f"upload-{digest}"


def _excerpt(text: str, length: int = 260) -> str:
    compact = re.sub(r"\s+", " ", text).strip()
    return compact if len(compact) <= length else compact[:length].rsplit(" ", 1)[0] + "…"
