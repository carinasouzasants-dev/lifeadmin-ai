from src.ai.chunking import chunk_text


def test_short_text_stays_in_one_chunk():
    assert chunk_text("Vencimento: 25/10/2026") == ["Vencimento: 25/10/2026"]


def test_empty_text_has_no_chunks():
    assert chunk_text("   ") == []


def test_long_text_overlaps_and_keeps_the_middle():
    text = ("A" * 500) + "VENCIMENTO" + ("B" * 500)
    chunks = chunk_text(text, size=400, overlap=80)

    assert len(chunks) > 1
    assert any("VENCIMENTO" in chunk for chunk in chunks)
    assert chunks[0].endswith("A") or "VENCIMENTO" in chunks[0]
