from src.ui.markdown import render_markdown


def test_bold_labels_become_a_list_without_asterisks():
    rendered = render_markdown(
        "Pontos principais:\n\n"
        "**Estrutura inicial:** frase mínima.\n"
        "**Verbo to be:** uso de am e is.\n"
    )

    assert "<strong>Estrutura inicial:</strong>" in rendered
    assert "<strong>Verbo to be:</strong>" in rendered
    assert "<ul>" in rendered
    assert "**" not in rendered


def test_dash_list_and_inline_code_are_rendered():
    rendered = render_markdown(
        "Regras:\n"
        "- Use `am` com I.\n"
        "- Use `is` com he.\n"
    )

    assert rendered.count("<li>") == 2
    assert "<code>am</code>" in rendered
    assert "<code>is</code>" in rendered


def test_html_in_the_answer_is_escaped():
    rendered = render_markdown("Atenção: <script>alert(1)</script>")

    assert "<script>" not in rendered
    assert "&lt;script&gt;" in rendered
