from src.ui.chat import SOURCE_PREVIEW_CHARS, sources_html


def test_sources_are_escaped_before_going_to_the_page():
    html = sources_html([{"label": "a.txt · trecho 1", "content": "<script>alert(1)</script>"}])

    assert "<script>" not in html
    assert "&lt;script&gt;" in html
    assert "Trechos usados (1)" in html


def test_long_excerpt_is_shortened():
    html = sources_html([{"label": "a.txt · trecho 1", "content": "x" * (SOURCE_PREVIEW_CHARS + 50)}])

    assert "x" * SOURCE_PREVIEW_CHARS + "…" in html


def test_answer_without_sources_shows_no_box():
    assert sources_html([]) == ""
