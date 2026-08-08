from research_assistant.demo_data import DEMO_PAPERS, seed_demo_data
from research_assistant.domain import Chunk, Paper
from research_assistant.retrieval import HybridRetriever
from research_assistant.storage import PaperStore


def test_retrieval_returns_page_citation(tmp_path):
    store = PaperStore(tmp_path / "papers.db")
    seed_demo_data(store)

    results = HybridRetriever(store).search("hardware latency quantization", limit=2)

    assert results
    assert results[0].paper.id in {"demo-edge-003", "arxiv-1905.02244"}
    assert "p." in results[0].citation


def test_traditional_chinese_query_retrieves_english_evidence(tmp_path):
    store = PaperStore(tmp_path / "papers.db")
    seed_demo_data(store)

    results = HybridRetriever(store).search("如何在嵌入式硬體部署視覺模型？", limit=2)

    assert results
    assert results[0].paper.id in {"demo-edge-003", "arxiv-1905.02244"}


def test_seed_fills_curated_library_without_deleting_user_papers(tmp_path):
    store = PaperStore(tmp_path / "papers.db")
    user_paper = Paper(id="user-paper", title="My Paper", abstract="Mine", source="uploaded_pdf")
    user_chunk = Chunk(
        id="user-chunk",
        paper_id=user_paper.id,
        page=1,
        section="Document",
        content="Private local research notes",
    )
    store.upsert_paper(user_paper, [user_chunk])

    seed_demo_data(store)
    seed_demo_data(store)

    assert store.get_paper("user-paper") == user_paper
    assert store.count()[0] == len(DEMO_PAPERS) + 1
