from research_assistant.domain import Chunk, Paper
from research_assistant.storage import PaperStore


def test_upsert_and_delete_are_consistent(tmp_path):
    store = PaperStore(tmp_path / "papers.db")
    paper = Paper(id="p1", title="Paper One", abstract="Abstract", source="test")
    chunks = [Chunk(id="c1", paper_id="p1", page=1, section="Intro", content="Evidence")]

    store.upsert_paper(paper, chunks)
    assert store.count() == (1, 1)
    assert store.list_chunks("p1")[0].page == 1

    store.delete_paper("p1")
    assert store.count() == (0, 0)


def test_upsert_replaces_old_chunks(tmp_path):
    store = PaperStore(tmp_path / "papers.db")
    paper = Paper(id="p1", title="Paper One", abstract="Abstract", source="test")
    old = Chunk(id="old", paper_id="p1", page=1, section="A", content="Old")
    new = Chunk(id="new", paper_id="p1", page=2, section="B", content="New")

    store.upsert_paper(paper, [old])
    store.upsert_paper(paper, [new])

    assert [chunk.id for chunk in store.list_chunks("p1")] == ["new"]

