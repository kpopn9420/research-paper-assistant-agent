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
      .block-container {max-width: 1180px; padding-top: 4.75rem; padding-bottom: 4rem;}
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
      .st-key-language-switch {
        max-width:250px;
        margin:0 0 .75rem auto;
        position:relative;
        z-index:2;
      }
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

COPY = {
    "en": {
        "language": "Language / 語言",
        "mode_demo": "Zero-cost demo",
        "mode_live": "Live AI",
        "agent_caption": "Every action is routed through one bounded LangGraph workflow.",
        "discover": "Discover",
        "upload": "Upload PDF",
        "compare": "Compare",
        "library": "Library",
        "how": "How it works",
        "papers": "Papers",
        "chunks": "Evidence chunks",
        "live_warning": "Live mode requested, but OPENAI_API_KEY is not configured. Demo mode is active.",
        "eyebrow": "Academic research workspace",
        "hero_title": "Ask papers.<br>Inspect the evidence.",
        "hero_text": "Search a local collection, ingest complete PDFs, compare methods with page-level citations, and inspect the Agent path behind every answer.",
        "trace": "Agent trace",
        "session_limit": "This session reached the five-request Live AI demo limit.",
        "discover_title": "Discover research",
        "discover_caption": "Search the local evidence collection for free, or explicitly query arXiv.",
        "examples": "Try an example question",
        "question": "Research question",
        "question_placeholder": "e.g. How do research agents keep answers traceable?",
        "source": "Source",
        "internal": "Internal collection",
        "arxiv": "Latest on arXiv",
        "run": "Run Agent",
        "enter_question": "Enter a research question first.",
        "running": "The Agent is selecting and running a tool…",
        "workflow_error": "The workflow could not finish",
        "upload_title": "Ingest a complete paper",
        "upload_caption": "All pages are processed. Every chunk retains its page number for later citations.",
        "pdf_document": "PDF document",
        "pages": "Pages",
        "stored": "Stored",
        "not_yet": "Not yet",
        "detected_title": "Detected title",
        "preview": "Preview extracted evidence",
        "privacy": "Only ingest documents you are allowed to process. Public demos should not use confidential PDFs.",
        "add_library": "Add to research library",
        "added": "Added all {pages} pages. Reloading the workspace…",
        "compare_title": "Compare two papers",
        "compare_caption": "The comparison retrieves evidence from each selected paper before writing the table.",
        "paper_a": "Paper A",
        "paper_b": "Paper B",
        "focus": "Optional focus",
        "focus_placeholder": "methods, evaluation, limitations…",
        "compare_agent": "Compare with Agent",
        "retrieving": "Retrieving evidence from both papers…",
        "need_two": "Add at least two papers to run a comparison.",
        "library_title": "Research library",
        "library_caption": "Metadata and evidence chunks are deleted together in one SQLite transaction.",
        "open_source": "Open source",
        "chunk_count": "{count} evidence chunks",
        "delete": "Delete paper",
        "how_title": "How the Agent works",
        "how_caption": "Unlike the original interface, buttons do not bypass the Agent.",
        "demo_title": "Demo mode",
        "demo_text": "Local hybrid retrieval, deterministic answers, page citations, and no API cost.",
        "live_title": "Live AI mode",
        "live_text": "Optional server-side OpenAI key, grounded synthesis, and a five-request session limit.",
    },
    "zh-TW": {
        "language": "語言 / Language",
        "mode_demo": "零成本展示模式",
        "mode_live": "Live AI 模式",
        "agent_caption": "每項操作都會經過有步數限制的 LangGraph 工作流程。",
        "discover": "探索論文",
        "upload": "上傳 PDF",
        "compare": "論文比較",
        "library": "論文資料庫",
        "how": "運作方式",
        "papers": "論文數量",
        "chunks": "證據區塊",
        "live_warning": "已指定 Live 模式，但尚未設定 OPENAI_API_KEY，目前改用展示模式。",
        "eyebrow": "學術研究工作空間",
        "hero_title": "向論文提問，<br>也看得見證據。",
        "hero_text": "搜尋內部論文、解析完整 PDF、以頁碼引用比較研究方法，並查看每次回答背後的 Agent 執行路徑。",
        "trace": "Agent 執行軌跡",
        "session_limit": "這個瀏覽器工作階段已達 Live AI 五次使用上限。",
        "discover_title": "探索研究資料",
        "discover_caption": "免費搜尋內部證據資料庫，或指定查詢最新 arXiv 論文。",
        "examples": "不知道怎麼問？試試範例問題",
        "question": "研究問題",
        "question_placeholder": "例如：研究型 Agent 如何讓回答過程可以追蹤？",
        "source": "資料來源",
        "internal": "內部論文資料庫",
        "arxiv": "最新 arXiv 論文",
        "run": "執行 Agent",
        "enter_question": "請先輸入研究問題。",
        "running": "Agent 正在選擇並執行工具…",
        "workflow_error": "工作流程無法完成",
        "upload_title": "匯入完整論文",
        "upload_caption": "系統會處理所有頁面，並保留每個文字區塊的頁碼以供引用。",
        "pdf_document": "PDF 論文",
        "pages": "頁數",
        "stored": "儲存狀態",
        "not_yet": "尚未儲存",
        "detected_title": "偵測到的標題",
        "preview": "預覽擷取內容",
        "privacy": "請只匯入你有權處理的文件；公開展示網站不應上傳機密論文。",
        "add_library": "加入論文資料庫",
        "added": "已加入全部 {pages} 頁，正在重新載入工作空間…",
        "compare_title": "比較兩篇論文",
        "compare_caption": "系統會先從兩篇指定論文檢索證據，再建立比較表。",
        "paper_a": "論文 A",
        "paper_b": "論文 B",
        "focus": "比較重點（選填）",
        "focus_placeholder": "研究方法、評估方式、限制…",
        "compare_agent": "使用 Agent 比較",
        "retrieving": "正在從兩篇論文取得證據…",
        "need_two": "至少需要兩篇論文才能進行比較。",
        "library_title": "論文資料庫",
        "library_caption": "刪除論文時，相關 metadata 與證據區塊會在同一筆 SQLite 交易中一起移除。",
        "open_source": "開啟原始來源",
        "chunk_count": "{count} 個證據區塊",
        "delete": "刪除論文",
        "how_title": "Agent 如何運作",
        "how_caption": "新版介面的每個功能都會真正經過 Agent，不會繞過工作流程直接呼叫工具。",
        "demo_title": "展示模式",
        "demo_text": "使用本機混合檢索、確定性回答與頁碼引用，不會產生 API 費用。",
        "live_title": "Live AI 模式",
        "live_text": "可選用伺服器端 OpenAI Key 進行證據式統整，每個工作階段最多五次。",
    },
}

if "language_choice" not in st.session_state:
    st.session_state.language_choice = "中文"


def reset_localized_content() -> None:
    for key in ("search_query", "last_response", "comparison_response"):
        st.session_state.pop(key, None)


with st.container(key="language-switch"):
    language_choice = st.segmented_control(
        "Language / 語言",
        options=("中文", "English"),
        key="language_choice",
        on_change=reset_localized_content,
        label_visibility="collapsed",
        width="stretch",
    )
language = "zh-TW" if language_choice == "中文" else "en"


def t(key: str) -> str:
    return COPY[language][key]

with st.sidebar:
    st.markdown("## 🔬 Paper Agent")
    mode_label = t("mode_live") if settings.live_ai_enabled else t("mode_demo")
    st.markdown(f'<span class="mode">● {mode_label}</span>', unsafe_allow_html=True)
    st.caption(t("agent_caption"))
    section = st.radio(
        "Navigate",
        ("discover", "upload", "compare", "library", "how"),
        format_func=lambda value: t(value),
        label_visibility="collapsed",
    )
    st.divider()
    st.metric(t("papers"), paper_count)
    st.metric(t("chunks"), chunk_count)
    if settings.app_mode == "live" and not settings.openai_api_key:
        st.warning(t("live_warning"))

st.markdown(
    f"""
    <div class="hero">
      <div class="eyebrow" style="color:#bfc0ff">{t("eyebrow")}</div>
      <h1>{t("hero_title")}</h1>
      <p>{t("hero_text")}</p>
    </div>
    """,
    unsafe_allow_html=True,
)


def show_trace(response: ResearchResponse) -> None:
    st.markdown(f"#### {t('trace')}")
    st.markdown(
        "".join(f'<span class="trace">{html.escape(step)}</span>' for step in response.trace),
        unsafe_allow_html=True,
    )


def invoke_agent(**kwargs) -> ResearchResponse:
    if settings.live_ai_enabled:
        used = st.session_state.get("live_requests", 0)
        if used >= 5:
            raise RuntimeError(t("session_limit"))
        st.session_state.live_requests = used + 1
    return agent.run(**kwargs)


if section == "discover":
    st.markdown(f"### {t('discover_title')}")
    st.caption(t("discover_caption"))

    example_questions = (
        (
            "研究型 Agent 如何讓回答過程可以追蹤？",
            "哪些方法能提升 RAG 引用的可靠性？",
            "如何在嵌入式硬體上部署精簡視覺模型？",
            "論文比較時應該評估哪些面向？",
        )
        if language == "zh-TW"
        else (
            "How do research agents keep answers traceable?",
            "What techniques improve RAG citation quality?",
            "How are compact vision models deployed on embedded hardware?",
            "Which dimensions matter when comparing research papers?",
        )
    )
    st.markdown(f"#### {t('examples')}")
    example_columns = st.columns(2)
    for index, example in enumerate(example_questions):
        if example_columns[index % 2].button(
            example,
            key=f"example-{language}-{index}",
            use_container_width=True,
        ):
            st.session_state.search_query = example
            st.rerun()

    with st.form("search"):
        query = st.text_input(
            t("question"),
            placeholder=t("question_placeholder"),
            key="search_query",
        )
        source = st.segmented_control(
            t("source"),
            options=("internal", "arxiv"),
            format_func=lambda value: t(value),
            default="internal",
        )
        submitted = st.form_submit_button(t("run"), type="primary", use_container_width=True)
    if submitted:
        if not query.strip():
            st.warning(t("enter_question"))
        else:
            try:
                with st.spinner(t("running")):
                    response = invoke_agent(
                        query=query,
                        requested_intent="arxiv" if source == "arxiv" else "search",
                        language=language,
                    )
                st.session_state.last_response = response
            except Exception as error:  # noqa: BLE001 - UI boundary must render tool failures
                st.error(f"{t('workflow_error')}: {error}")
    if response := st.session_state.get("last_response"):
        st.markdown(response.answer)
        show_trace(response)

elif section == "upload":
    st.markdown(f"### {t('upload_title')}")
    st.caption(t("upload_caption"))
    uploaded = st.file_uploader(t("pdf_document"), type=("pdf",), accept_multiple_files=False)
    if uploaded:
        try:
            parsed = parse_pdf(uploaded.getvalue(), uploaded.name)
            left, middle, right = st.columns(3)
            left.metric(t("pages"), parsed.page_count)
            middle.metric(t("chunks"), len(parsed.chunks))
            right.metric(t("stored"), t("not_yet"))
            st.markdown(f"**{t('detected_title')}：** {parsed.paper.title}")
            with st.expander(t("preview")):
                st.write(parsed.chunks[0].content[:1_200])
            st.info(t("privacy"))
            if st.button(t("add_library"), type="primary"):
                store.upsert_paper(parsed.paper, parsed.chunks)
                st.cache_resource.clear()
                st.success(t("added").format(pages=parsed.page_count))
                st.rerun()
        except Exception as error:  # noqa: BLE001 - PDF libraries expose multiple exception types
            st.error(str(error))

elif section == "compare":
    st.markdown(f"### {t('compare_title')}")
    st.caption(t("compare_caption"))
    papers = store.list_papers()
    labels = {paper.id: paper.title for paper in papers}
    if len(papers) < 2:
        st.info(t("need_two"))
    else:
        first, second = st.columns(2)
        first_id = first.selectbox(t("paper_a"), labels, format_func=labels.get)
        second_options = [paper_id for paper_id in labels if paper_id != first_id]
        second_id = second.selectbox(t("paper_b"), second_options, format_func=labels.get)
        focus = st.text_input(t("focus"), placeholder=t("focus_placeholder"))
        if st.button(t("compare_agent"), type="primary", use_container_width=True):
            try:
                with st.spinner(t("retrieving")):
                    response = invoke_agent(
                        query=focus
                        or (
                            "比較研究目標、方法、評估方式與限制"
                            if language == "zh-TW"
                            else "Compare research goals, methods, evaluation, and limitations"
                        ),
                        requested_intent="compare",
                        paper_ids=(first_id, second_id),
                        language=language,
                    )
                st.session_state.comparison_response = response
            except Exception as error:  # noqa: BLE001 - UI boundary must render tool failures
                st.error(str(error))
        if response := st.session_state.get("comparison_response"):
            st.markdown(response.answer)
            show_trace(response)

elif section == "library":
    st.markdown(f"### {t('library_title')}")
    st.caption(t("library_caption"))
    for paper in store.list_papers():
        with st.expander(f"{paper.title} · {paper.source}"):
            st.write(paper.abstract)
            if paper.source_url:
                st.link_button(t("open_source"), paper.source_url)
            chunks = store.list_chunks(paper.id)
            st.caption(t("chunk_count").format(count=len(chunks)))
            if paper.source not in {"demo", "curated_arxiv"} and st.button(
                t("delete"),
                key=f"delete-{paper.id}",
            ):
                store.delete_paper(paper.id)
                st.cache_resource.clear()
                st.rerun()

else:
    st.markdown(f"### {t('how_title')}")
    st.caption(t("how_caption"))
    graph_labels = (
        {
            "user": "使用者",
            "planner": "規劃器",
            "search": "內部檢索",
            "arxiv": "arXiv 工具",
            "compare": "證據式比較",
            "answer": "具依據的回答",
            "route_search": "搜尋",
            "route_latest": "最新論文",
            "route_compare": "比較",
        }
        if language == "zh-TW"
        else {
            "user": "User",
            "planner": "Planner",
            "search": "Internal retrieval",
            "arxiv": "arXiv tool",
            "compare": "Evidence comparison",
            "answer": "Grounded synthesis",
            "route_search": "search",
            "route_latest": "latest",
            "route_compare": "compare",
        }
    )
    st.graphviz_chart(
        f"""
        digraph Agent {{
          rankdir=LR;
          node [shape=box style="rounded,filled" fillcolor="#F0F1FF" color="#7777C8"];
          User [label="{graph_labels['user']}" shape=oval fillcolor="#171A2B" fontcolor="white"];
          Planner [label="{graph_labels['planner']}"];
          Search [label="{graph_labels['search']}"];
          Arxiv [label="{graph_labels['arxiv']}"];
          Compare [label="{graph_labels['compare']}"];
          Answer [label="{graph_labels['answer']}" fillcolor="#E8F7F1"];
          User -> Planner;
          Planner -> Search [label="{graph_labels['route_search']}"];
          Planner -> Arxiv [label="{graph_labels['route_latest']}"];
          Planner -> Compare [label="{graph_labels['route_compare']}"];
          Search -> Answer;
          Arxiv -> Answer;
          Compare -> Answer;
        }}
        """,
        use_container_width=True,
    )
    left, right = st.columns(2)
    with left:
        st.markdown(f"#### {t('demo_title')}")
        st.write(t("demo_text"))
    with right:
        st.markdown(f"#### {t('live_title')}")
        st.write(t("live_text"))
