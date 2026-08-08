from research_assistant.agent import ResearchAgent
from research_assistant.config import Settings
from research_assistant.demo_data import seed_demo_data
from research_assistant.services import PaperServices
from research_assistant.storage import PaperStore


def make_agent(tmp_path):
    store = PaperStore(tmp_path / "papers.db")
    seed_demo_data(store)
    settings = Settings(
        database_path=tmp_path / "papers.db",
        app_mode="demo",
        openai_api_key="",
        openai_model="unused",
    )
    return ResearchAgent(PaperServices(store), settings)


def test_search_uses_the_graph_and_returns_trace(tmp_path):
    agent = make_agent(tmp_path)

    response = agent.run("page citations and retrieval")

    assert response.intent == "search"
    assert response.results
    assert response.trace[0] == "Planner → search"
    assert response.trace[-1] == "Deterministic demo synthesis"


def test_comparison_is_grounded_in_two_selected_papers(tmp_path):
    agent = make_agent(tmp_path)

    response = agent.run(
        "Compare methods and evaluation",
        requested_intent="compare",
        paper_ids=("demo-agent-001", "demo-rag-002"),
    )

    assert response.intent == "compare"
    assert "p." in response.answer
    assert "Evidence-grounded comparison" in response.answer

