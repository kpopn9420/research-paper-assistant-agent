from __future__ import annotations

from .domain import Chunk, Paper
from .storage import PaperStore

DEMO_PAPERS = (
    (
        Paper(
            id="demo-agent-001",
            title="Tool-Using Agents for Literature Review",
            abstract="A demonstration paper about planning, tool selection, retrieval, and traceable synthesis.",
            source="demo",
            published_at="2025-05-12",
        ),
        (
            "The system routes each research question to retrieval, ingestion, or comparison tools. "
            "A bounded state machine records every decision and prevents repeated tool calls.",
            "Evaluation measures answer relevance, citation coverage, tool-selection accuracy, and latency. "
            "Explicit traces make failures easier to inspect than a single opaque prompt.",
        ),
    ),
    (
        Paper(
            id="demo-rag-002",
            title="Evidence-Grounded Retrieval for Academic Documents",
            abstract="A demonstration paper about page-aware chunking and grounded academic answers.",
            source="demo",
            published_at="2025-03-08",
        ),
        (
            "Full documents are split by page and section with overlapping chunks. Every chunk keeps the "
            "paper identifier, page number, section heading, and source URL as metadata.",
            "Hybrid retrieval combines word and character vector scores. Answers cite the exact retrieved "
            "page, allowing readers to verify whether each claim is supported.",
        ),
    ),
    (
        Paper(
            id="demo-edge-003",
            title="Efficient Vision Models on Embedded Devices",
            abstract="A demonstration paper about deploying compact recognition models with hardware constraints.",
            source="demo",
            published_at="2024-11-21",
        ),
        (
            "The embedded pipeline applies quantization and operator profiling before deployment. Memory, "
            "latency, and accuracy are measured together instead of reporting accuracy alone.",
            "Hardware-in-the-loop tests reveal preprocessing and data-transfer bottlenecks that are not "
            "visible in desktop-only evaluation.",
        ),
    ),
    (
        Paper(
            id="demo-compare-004",
            title="Transparent Comparison of Research Methods",
            abstract="A demonstration paper proposing evidence tables for comparing academic methods.",
            source="demo",
            published_at="2024-08-17",
        ),
        (
            "Comparisons are structured by research goal, data, method, evaluation, limitations, and practical "
            "cost. Each row must point to evidence from both papers or explicitly mark missing evidence.",
            "A comparison should distinguish statements found in the source from analyst inference. This "
            "reduces confident but unsupported summaries.",
        ),
    ),
)


def seed_demo_data(store: PaperStore) -> None:
    if store.count()[0] > 0:
        return
    for paper, texts in DEMO_PAPERS:
        chunks = [
            Chunk(
                id=f"{paper.id}-p{index}-c0",
                paper_id=paper.id,
                page=index,
                section="Demo content",
                content=text,
            )
            for index, text in enumerate(texts, start=1)
        ]
        store.upsert_paper(paper, chunks)

