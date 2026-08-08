from __future__ import annotations

import html

import streamlit as st

from research_assistant.agent import ResearchAgent, ResearchResponse
from research_assistant.config import Settings
from research_assistant.demo_data import seed_demo_data
from research_assistant.pdf_ingestion import parse_pdf
from research_assistant.services import PaperServices
from research_assistant.storage import PaperStore

st.set_page_config(
    page_title="Research Paper Assistant",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      .block-container {max-width: 1180px; padding-top: 2rem; padding-bottom: 4rem;}
      [data-testid="stSidebar"] {border-right: 1px solid #e7e9f2;}
      .eyebrow {font-size: .78rem; font-weight: 750; letter-spacing: .12em;
                color: #5B5BD6; text-transform: uppercase;}
      .hero {padding: 1.7rem 1.8rem; border-radius: 24px;
             background: linear-gradient(125deg,#171a2b 0%,#30306f 58%,#625be7 100%);
             color: white; box-shadow: 0 18px 55px rgba(50,48,110,.18); margin-bottom: 1.4rem;}
      .hero h1 {margin: .25rem 0 .55rem; font-size: clamp(2rem,5vw,3.6rem); line-height: 1.03;}
      .hero p {max-width: 730px; color: #e7e7ff; font-size: 1.02rem; margin: 0;}
      .mode {display:inline-flex;align-items:center;gap:.45rem;padding:.35rem .7rem;border-radius:999px;
             background:#eef0ff;color:#3939a7;font-size:.8rem;font-weight:700;}
      .trace {display:inline-block;padding:.28rem .58rem;margin:.12rem;border-radius:999px;
              background:#f0f1f7;color:#4a4e5e;font-size:.75rem;}
      .metric-card {padding:1rem 1.1rem;border:1px solid #e8e9f1;border-radius:16px;background:#fff;}
      .small-muted {color:#74798b;font-size:.85rem;}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def bootstrap() -> tuple[Settings, PaperStore, ResearchAgent]:
    settings = Settings.from_env()
    store = PaperStore(settings.database_path)
    seed_demo_data(store)
    services = PaperServices(store)
    return settings, store, ResearchAgent(services, settings)


settings, store, agent = bootstrap()
paper_count, chunk_count = store.count()

with st.sidebar:
    st.markdown("## 🔬 Paper Agent")
    mode_label = "Live AI" if settings.live_ai_enabled else "Zero-cost demo"
    st.markdown(f'<span class="mode">● {mode_label}</span>', unsafe_allow_html=True)
    st.caption("Every action is routed through one bounded LangGraph workflow.")
    section = st.radio(
        "Navigate",
        ("Discover", "Upload PDF", "Compare", "Library", "How it works"),
        label_visibility="collapsed",
    )
    st.divider()
    st.metric("Papers", paper_count)
    st.metric("Evidence chunks", chunk_count)
    if settings.app_mode == "live" and not settings.openai_api_key:
        st.warning("Live mode requested, but OPENAI_API_KEY is not configured. Demo mode is active.")

st.markdown(
    """
    <div class="hero">
      <div class="eyebrow" style="color:#bfc0ff">Academic research workspace</div>
      <h1>Ask papers.<br>Inspect the evidence.</h1>
      <p>Search a local collection, ingest complete PDFs, compare methods with page-level citations,
      and inspect the Agent path behind every answer.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


def show_trace(response: ResearchResponse) -> None:
    st.markdown("#### Agent trace")
    st.markdown(
        "".join(f'<span class="trace">{html.escape(step)}</span>' for step in response.trace),
        unsafe_allow_html=True,
    )


def invoke_agent(**kwargs) -> ResearchResponse:
    if settings.live_ai_enabled:
        used = st.session_state.get("live_requests", 0)
        if used >= 5:
            raise RuntimeError("This session reached the five-request Live AI demo limit.")
        st.session_state.live_requests = used + 1
    return agent.run(**kwargs)


if section == "Discover":
    st.markdown("### Discover research")
    st.caption("Search the local evidence collection for free, or explicitly query arXiv.")
    with st.form("search"):
        query = st.text_input(
            "Research question",
            placeholder="e.g. How do research agents keep answers traceable?",
        )
        source = st.segmented_control(
            "Source",
            options=("Internal collection", "Latest on arXiv"),
            default="Internal collection",
        )
        submitted = st.form_submit_button("Run Agent", type="primary", use_container_width=True)
    if submitted:
        if not query.strip():
            st.warning("Enter a research question first.")
        else:
            try:
                with st.spinner("The Agent is selecting and running a tool…"):
                    response = invoke_agent(
                        query=query,
                        requested_intent="arxiv" if source == "Latest on arXiv" else "search",
                    )
                st.session_state.last_response = response
            except Exception as error:  # noqa: BLE001 - UI boundary must render tool failures
                st.error(f"The workflow could not finish: {error}")
    if response := st.session_state.get("last_response"):
        st.markdown(response.answer)
        show_trace(response)

elif section == "Upload PDF":
    st.markdown("### Ingest a complete paper")
    st.caption("All pages are processed. Every chunk retains its page number for later citations.")
    uploaded = st.file_uploader("PDF document", type=("pdf",), accept_multiple_files=False)
    if uploaded:
        try:
            parsed = parse_pdf(uploaded.getvalue(), uploaded.name)
            left, middle, right = st.columns(3)
            left.metric("Pages", parsed.page_count)
            middle.metric("Chunks", len(parsed.chunks))
            right.metric("Stored", "Not yet")
            st.markdown(f"**Detected title:** {parsed.paper.title}")
            with st.expander("Preview extracted evidence"):
                st.write(parsed.chunks[0].content[:1_200])
            st.info("Only ingest documents you are allowed to process. Public demos should not use confidential PDFs.")
            if st.button("Add to research library", type="primary"):
                store.upsert_paper(parsed.paper, parsed.chunks)
                st.cache_resource.clear()
                st.success(f"Added all {parsed.page_count} pages. Reloading the workspace…")
                st.rerun()
        except Exception as error:  # noqa: BLE001 - PDF libraries expose multiple exception types
            st.error(str(error))

elif section == "Compare":
    st.markdown("### Compare two papers")
    st.caption("The comparison retrieves evidence from each selected paper before writing the table.")
    papers = store.list_papers()
    labels = {paper.id: paper.title for paper in papers}
    if len(papers) < 2:
        st.info("Add at least two papers to run a comparison.")
    else:
        first, second = st.columns(2)
        first_id = first.selectbox("Paper A", labels, format_func=labels.get)
        second_options = [paper_id for paper_id in labels if paper_id != first_id]
        second_id = second.selectbox("Paper B", second_options, format_func=labels.get)
        focus = st.text_input("Optional focus", placeholder="methods, evaluation, limitations…")
        if st.button("Compare with Agent", type="primary", use_container_width=True):
            try:
                with st.spinner("Retrieving evidence from both papers…"):
                    response = invoke_agent(
                        query=focus or "Compare research goals, methods, evaluation, and limitations",
                        requested_intent="compare",
                        paper_ids=(first_id, second_id),
                    )
                st.session_state.comparison_response = response
            except Exception as error:  # noqa: BLE001 - UI boundary must render tool failures
                st.error(str(error))
        if response := st.session_state.get("comparison_response"):
            st.markdown(response.answer)
            show_trace(response)

elif section == "Library":
    st.markdown("### Research library")
    st.caption("Metadata and evidence chunks are deleted together in one SQLite transaction.")
    for paper in store.list_papers():
        with st.expander(f"{paper.title} · {paper.source}"):
            st.write(paper.abstract)
            if paper.source_url:
                st.link_button("Open source", paper.source_url)
            chunks = store.list_chunks(paper.id)
            st.caption(f"{len(chunks)} evidence chunks")
            if paper.source != "demo" and st.button("Delete paper", key=f"delete-{paper.id}"):
                store.delete_paper(paper.id)
                st.cache_resource.clear()
                st.rerun()

else:
    st.markdown("### How the Agent works")
    st.caption("Unlike the original interface, buttons do not bypass the Agent.")
    st.graphviz_chart(
        """
        digraph Agent {
          rankdir=LR;
          node [shape=box style="rounded,filled" fillcolor="#F0F1FF" color="#7777C8"];
          User [shape=oval fillcolor="#171A2B" fontcolor="white"];
          Planner;
          Search [label="Internal retrieval"];
          Arxiv [label="arXiv tool"];
          Compare [label="Evidence comparison"];
          Answer [label="Grounded synthesis" fillcolor="#E8F7F1"];
          User -> Planner;
          Planner -> Search [label="search"];
          Planner -> Arxiv [label="latest"];
          Planner -> Compare [label="compare"];
          Search -> Answer;
          Arxiv -> Answer;
          Compare -> Answer;
        }
        """,
        use_container_width=True,
    )
    left, right = st.columns(2)
    with left:
        st.markdown("#### Demo mode")
        st.write("Local hybrid retrieval, deterministic answers, page citations, and no API cost.")
    with right:
        st.markdown("#### Live AI mode")
        st.write("Optional server-side OpenAI key, grounded synthesis, and a five-request session limit.")
