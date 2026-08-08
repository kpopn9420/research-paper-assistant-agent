from __future__ import annotations

import operator
from dataclasses import dataclass
from typing import Annotated, Literal, NotRequired, TypedDict

from langgraph.graph import END, StateGraph

from .config import Settings
from .domain import Paper, SearchResult
from .services import Comparison, PaperServices

Intent = Literal["search", "arxiv", "compare"]


class AgentState(TypedDict):
    query: str
    requested_intent: NotRequired[Intent | None]
    intent: NotRequired[Intent]
    paper_ids: NotRequired[tuple[str, str] | None]
    results: NotRequired[list[SearchResult]]
    arxiv_papers: NotRequired[list[Paper]]
    comparison: NotRequired[Comparison]
    answer: NotRequired[str]
    trace: Annotated[list[str], operator.add]


@dataclass(frozen=True, slots=True)
class ResearchResponse:
    intent: Intent
    answer: str
    trace: tuple[str, ...]
    results: tuple[SearchResult, ...] = ()
    arxiv_papers: tuple[Paper, ...] = ()


class ResearchAgent:
    """A bounded LangGraph workflow used by every UI action."""

    def __init__(self, services: PaperServices, settings: Settings):
        self.services = services
        self.settings = settings
        self.graph = self._build_graph()

    def _build_graph(self):
        graph = StateGraph(AgentState)
        graph.add_node("plan", self._plan)
        graph.add_node("search_internal", self._search_internal)
        graph.add_node("search_arxiv", self._search_arxiv)
        graph.add_node("compare", self._compare)
        graph.add_node("synthesize", self._synthesize)
        graph.set_entry_point("plan")
        graph.add_conditional_edges(
            "plan",
            lambda state: state["intent"],
            {"search": "search_internal", "arxiv": "search_arxiv", "compare": "compare"},
        )
        graph.add_edge("search_internal", "synthesize")
        graph.add_edge("search_arxiv", "synthesize")
        graph.add_edge("compare", "synthesize")
        graph.add_edge("synthesize", END)
        return graph.compile()

    def run(
        self,
        query: str,
        requested_intent: Intent | None = None,
        paper_ids: tuple[str, str] | None = None,
    ) -> ResearchResponse:
        state: AgentState = {
            "query": query.strip(),
            "requested_intent": requested_intent,
            "paper_ids": paper_ids,
            "trace": [],
        }
        output = self.graph.invoke(
            state,
            config={"recursion_limit": self.settings.max_agent_steps + 4},
        )
        return ResearchResponse(
            intent=output["intent"],
            answer=output["answer"],
            trace=tuple(output["trace"]),
            results=tuple(output.get("results", [])),
            arxiv_papers=tuple(output.get("arxiv_papers", [])),
        )

    def _plan(self, state: AgentState) -> dict:
        requested = state.get("requested_intent")
        if requested:
            intent = requested
        else:
            query = state["query"].lower()
            if any(token in query for token in ("compare", "comparison", "比較")):
                intent = "compare"
            elif any(token in query for token in ("arxiv", "latest", "recent", "最新")):
                intent = "arxiv"
            else:
                intent = "search"
        return {"intent": intent, "trace": [f"Planner → {intent}"]}

    def _search_internal(self, state: AgentState) -> dict:
        results = self.services.search(state["query"], self.settings.max_search_results)
        return {"results": results, "trace": [f"Internal retrieval → {len(results)} papers"]}

    def _search_arxiv(self, state: AgentState) -> dict:
        papers = self.services.fetch_arxiv(state["query"], self.settings.max_search_results)
        return {"arxiv_papers": papers, "trace": [f"arXiv tool → {len(papers)} papers"]}

    def _compare(self, state: AgentState) -> dict:
        paper_ids = state.get("paper_ids")
        if not paper_ids:
            raise ValueError("Comparison requires two selected paper IDs")
        comparison = self.services.compare(*paper_ids, focus=state["query"])
        return {"comparison": comparison, "trace": ["Comparison tool → evidence table"]}

    def _synthesize(self, state: AgentState) -> dict:
        if state["intent"] == "compare":
            draft = state["comparison"].markdown
        elif state["intent"] == "arxiv":
            papers = state.get("arxiv_papers", [])
            draft = _paper_list(papers, "Latest arXiv results")
        else:
            results = state.get("results", [])
            draft = _search_list(results)

        if self.settings.live_ai_enabled and state["intent"] != "arxiv":
            draft = self._live_synthesis(state["query"], draft)
            mode = "Live AI synthesis"
        else:
            mode = "Deterministic demo synthesis"
        return {"answer": draft, "trace": [mode]}

    def _live_synthesis(self, query: str, evidence: str) -> str:
        from langchain_openai import ChatOpenAI

        model = ChatOpenAI(
            model=self.settings.openai_model,
            api_key=self.settings.openai_api_key,
            temperature=0,
        )
        response = model.invoke(
            [
                (
                    "system",
                    "Answer only from the supplied evidence. Preserve every page citation. "
                    "Clearly label any inference and say when evidence is insufficient.",
                ),
                ("human", f"Question: {query}\n\nEvidence:\n{evidence}"),
            ]
        )
        return str(response.content)


def _search_list(results: list[SearchResult]) -> str:
    if not results:
        return "No matching evidence was found in the current collection."
    lines = ["### Retrieved evidence"]
    for result in results:
        excerpt = " ".join(result.chunk.content.split())[:360]
        lines.append(
            f"**{result.paper.title}** — score {result.score:.2f}\n\n"
            f"{excerpt}… **{result.citation}**"
        )
    return "\n\n".join(lines)


def _paper_list(papers: list[Paper], heading: str) -> str:
    if not papers:
        return "No papers were returned by arXiv."
    lines = [f"### {heading}"]
    for paper in papers:
        authors = ", ".join(paper.authors[:3])
        suffix = " et al." if len(paper.authors) > 3 else ""
        lines.append(
            f"- **[{paper.title}]({paper.source_url})** ({paper.published_at})  \n"
            f"  {authors}{suffix}"
        )
    return "\n".join(lines)

