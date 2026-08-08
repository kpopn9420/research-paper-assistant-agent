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

# Stable arXiv links with short, original summaries written for this portfolio demo.
# Bundling the summaries keeps the public app useful without a network call or paid API.
CURATED_RECORDS = (
    (
        "1706.03762",
        "Attention Is All You Need",
        "2017-06-12",
        "Introduces the Transformer, replacing recurrent sequence processing with self-attention.",
        "Topics: natural language processing, Transformer architecture, multi-head attention, positional encoding, machine translation, sequence modeling.",
    ),
    (
        "1810.04805",
        "BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding",
        "2018-10-11",
        "Pre-trains bidirectional language representations and adapts them to downstream NLP tasks.",
        "Topics: language model pretraining, masked language modeling, transfer learning, question answering, text classification, NLP evaluation.",
    ),
    (
        "2005.11401",
        "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks",
        "2020-05-22",
        "Combines neural retrieval with generation so answers can use an external document collection.",
        "Topics: RAG, dense retrieval, grounded generation, knowledge-intensive question answering, provenance, factual knowledge.",
    ),
    (
        "2004.04906",
        "Dense Passage Retrieval for Open-Domain Question Answering",
        "2020-04-10",
        "Uses separately encoded questions and passages for efficient dense open-domain retrieval.",
        "Topics: DPR, information retrieval, passage ranking, dual encoders, question answering, negative sampling.",
    ),
    (
        "2004.12832",
        "ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT",
        "2020-04-27",
        "Balances retrieval quality and efficiency through token-level late interaction between queries and passages.",
        "Topics: ColBERT, late interaction, document retrieval, ranking, contextual embeddings, search efficiency.",
    ),
    (
        "2310.11511",
        "Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection",
        "2023-10-17",
        "Lets a language model decide when to retrieve and critique whether generated content is supported.",
        "Topics: self-reflection, adaptive retrieval, critique tokens, factuality, citation quality, retrieval-augmented generation.",
    ),
    (
        "2210.03629",
        "ReAct: Synergizing Reasoning and Acting in Language Models",
        "2022-10-06",
        "Interleaves reasoning traces with actions so language models can use tools and external environments.",
        "Topics: AI agents, tool use, reasoning traces, planning, environment interaction, interpretable trajectories.",
    ),
    (
        "2302.04761",
        "Toolformer: Language Models Can Teach Themselves to Use Tools",
        "2023-02-09",
        "Studies how a language model can learn when and how to call external tools through self-supervision.",
        "Topics: tool-using language models, API calls, self-supervised learning, calculators, search, external knowledge.",
    ),
    (
        "2303.11366",
        "Reflexion: Language Agents with Verbal Reinforcement Learning",
        "2023-03-20",
        "Improves agent behavior by storing verbal feedback and reflecting on previous attempts.",
        "Topics: autonomous agents, reflection, memory, iterative improvement, reinforcement signals, task planning.",
    ),
    (
        "2308.08155",
        "AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation",
        "2023-08-16",
        "Organizes language-model applications as conversations among configurable agents, tools, and people.",
        "Topics: multi-agent systems, orchestration, human-in-the-loop, code execution, agent collaboration, workflows.",
    ),
    (
        "2106.09685",
        "LoRA: Low-Rank Adaptation of Large Language Models",
        "2021-06-17",
        "Adapts large models with trainable low-rank matrices while keeping the original weights frozen.",
        "Topics: parameter-efficient fine-tuning, low-rank adaptation, LLM training, memory efficiency, model adaptation.",
    ),
    (
        "2201.11903",
        "Chain-of-Thought Prompting Elicits Reasoning in Large Language Models",
        "2022-01-28",
        "Shows that intermediate reasoning examples can improve performance on multi-step language tasks.",
        "Topics: prompting, reasoning, few-shot learning, arithmetic, symbolic tasks, intermediate steps.",
    ),
    (
        "2305.18290",
        "Direct Preference Optimization: Your Language Model is Secretly a Reward Model",
        "2023-05-29",
        "Optimizes a language model directly from preference pairs without a separate reward model training stage.",
        "Topics: DPO, preference learning, alignment, RLHF alternatives, language model optimization, human feedback.",
    ),
    (
        "2212.08073",
        "Constitutional AI: Harmlessness from AI Feedback",
        "2022-12-15",
        "Uses written principles and AI-generated feedback to improve helpfulness and harmlessness.",
        "Topics: AI safety, constitutional principles, model alignment, harmlessness, red teaming, preference learning.",
    ),
    (
        "2010.11929",
        "An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale",
        "2020-10-22",
        "Applies a Transformer directly to image patches for large-scale visual recognition.",
        "Topics: Vision Transformer, ViT, image classification, patch embeddings, computer vision, transfer learning.",
    ),
    (
        "1905.02244",
        "Searching for MobileNetV3",
        "2019-05-06",
        "Designs mobile vision networks using hardware-aware architecture search and efficient nonlinearities.",
        "Topics: embedded AI, MobileNetV3, mobile inference, latency, neural architecture search, image recognition.",
    ),
    (
        "1905.11946",
        "EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks",
        "2019-05-28",
        "Scales network depth, width, and input resolution together to improve accuracy-efficiency tradeoffs.",
        "Topics: efficient neural networks, compound scaling, CNN, model size, FLOPs, edge deployment.",
    ),
    (
        "2103.00020",
        "Learning Transferable Visual Models From Natural Language Supervision",
        "2021-03-01",
        "Learns transferable image representations by matching images with natural-language descriptions.",
        "Topics: CLIP, vision-language learning, contrastive learning, zero-shot classification, multimodal models.",
    ),
    (
        "2304.02643",
        "Segment Anything",
        "2023-04-05",
        "Builds a promptable image segmentation model and a large segmentation dataset.",
        "Topics: image segmentation, foundation models, visual prompting, masks, computer vision datasets, zero-shot transfer.",
    ),
    (
        "2304.08485",
        "Visual Instruction Tuning",
        "2023-04-17",
        "Connects visual representations with a language model and tunes the system on multimodal instructions.",
        "Topics: LLaVA, multimodal assistant, vision-language model, instruction tuning, visual question answering.",
    ),
    (
        "2212.04356",
        "Robust Speech Recognition via Large-Scale Weak Supervision",
        "2022-12-06",
        "Trains a general speech recognition system from a large and diverse weakly supervised dataset.",
        "Topics: Whisper, automatic speech recognition, multilingual audio, transcription, weak supervision, robustness.",
    ),
    (
        "1707.06347",
        "Proximal Policy Optimization Algorithms",
        "2017-07-20",
        "Introduces a stable policy-gradient optimization method based on clipped probability ratios.",
        "Topics: reinforcement learning, PPO, policy gradients, optimization stability, agents, control tasks.",
    ),
    (
        "1602.05629",
        "Communication-Efficient Learning of Deep Networks from Decentralized Data",
        "2016-02-17",
        "Presents federated averaging for training a shared model across decentralized devices.",
        "Topics: federated learning, FedAvg, privacy, decentralized data, communication efficiency, mobile devices.",
    ),
    (
        "1609.02907",
        "Semi-Supervised Classification with Graph Convolutional Networks",
        "2016-09-09",
        "Uses localized graph convolutions for semi-supervised learning over network-structured data.",
        "Topics: graph neural networks, GCN, node classification, semi-supervised learning, graph representation.",
    ),
    (
        "1312.5602",
        "Playing Atari with Deep Reinforcement Learning",
        "2013-12-19",
        "Combines deep convolutional networks with reinforcement learning to learn control from pixels.",
        "Topics: deep Q-learning, DQN, reinforcement learning, experience replay, Atari, visual control.",
    ),
    (
        "1908.10084",
        "Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks",
        "2019-08-27",
        "Produces sentence embeddings that make semantic similarity search more computationally practical.",
        "Topics: sentence embeddings, semantic search, similarity, siamese networks, BERT, information retrieval.",
    ),
)

DEMO_PAPERS = (
    *DEMO_PAPERS,
    *(
        (
            Paper(
                id=f"arxiv-{arxiv_id}",
                title=title,
                abstract=summary,
                source="curated_arxiv",
                source_url=f"https://arxiv.org/abs/{arxiv_id}",
                published_at=published_at,
            ),
            (summary, topics),
        )
        for arxiv_id, title, published_at, summary, topics in CURATED_RECORDS
    ),
)


def seed_demo_data(store: PaperStore) -> None:
    for paper, texts in DEMO_PAPERS:
        if store.get_paper(paper.id) is not None:
            continue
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
