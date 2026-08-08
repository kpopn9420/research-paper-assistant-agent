from research_assistant.demo_data import seed_demo_data
from research_assistant.retrieval import HybridRetriever
from research_assistant.storage import PaperStore


def test_retrieval_returns_page_citation(tmp_path):
    store = PaperStore(tmp_path / "papers.db")
    seed_demo_data(store)

    results = HybridRetriever(store).search("hardware latency quantization", limit=2)

    assert results
    assert results[0].paper.id == "demo-edge-003"
    assert "p." in results[0].citation


def test_traditional_chinese_query_retrieves_english_evidence(tmp_path):
    store = PaperStore(tmp_path / "papers.db")
    seed_demo_data(store)

    results = HybridRetriever(store).search("如何在嵌入式硬體部署視覺模型？", limit=2)

    assert results
    assert results[0].paper.id == "demo-edge-003"
