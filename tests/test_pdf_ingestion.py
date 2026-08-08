import fitz

from research_assistant.pdf_ingestion import parse_pdf


def test_parser_keeps_every_pdf_page():
    document = fitz.open()
    first = document.new_page()
    first.insert_text((72, 72), "A Traceable Research Agent\n\nIntroduction evidence on page one.")
    second = document.new_page()
    second.insert_text((72, 72), "METHOD\n\nEvaluation evidence on page two.")
    payload = document.tobytes()
    document.close()

    parsed = parse_pdf(payload, "agent-paper.pdf")

    assert parsed.page_count == 2
    assert {chunk.page for chunk in parsed.chunks} == {1, 2}
    assert all(chunk.paper_id == parsed.paper.id for chunk in parsed.chunks)

