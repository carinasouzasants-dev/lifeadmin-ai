import pandas as pd

from src.data.service import render_profile, summarize_dataframe


def test_numeric_profile_uses_the_whole_table_and_skips_ids():
    frame = pd.DataFrame(
        {
            "id": [1, 2, 3],
            "categoria": ["energia", "internet", "agua"],
            "valor": [342.80, 99.90, 87.40],
        }
    )

    summary = summarize_dataframe(frame)
    profile = render_profile(summary, excerpt_row_limit=2)

    assert [column.column for column in summary.numeric] == ["valor"]
    assert profile.count("soma=530.10") == 1
    assert "energia: 342.80" in profile
    assert "primeiras 2 linhas" in profile
    assert summary.breakdown[0].category == "energia"


def test_total_row_is_not_summed_twice():
    frame = pd.DataFrame({"item": ["luz", "agua", "Total"], "valor": [100.0, 200.0, 300.0]})

    summary = summarize_dataframe(frame)

    assert summary.numeric[0].total == 300
    assert summary.numeric[0].count == 2
    assert [c.category for c in summary.breakdown] == ["agua", "luz"]
    assert summary.total_rows_ignored == 1
    assert "1 linha de total" in render_profile(summary)


def test_subtotal_and_grand_total_rows_are_ignored():
    frame = pd.DataFrame(
        {"item": ["luz", "Subtotal:", "agua", "TOTAL GERAL"], "valor": [100.0, 100.0, 200.0, 300.0]}
    )

    assert summarize_dataframe(frame).numeric[0].total == 300


def test_name_that_only_starts_with_total_is_kept():
    frame = pd.DataFrame({"item": ["Total Pass academia", "luz"], "valor": [90.0, 100.0]})

    summary = summarize_dataframe(frame)

    assert summary.numeric[0].total == 190
    assert summary.total_rows_ignored == 0


def test_sheet_with_only_a_total_row_still_has_numbers():
    frame = pd.DataFrame({"item": ["Total"], "valor": [300.0]})

    assert summarize_dataframe(frame).numeric[0].total == 300


def test_total_in_a_second_text_column_is_a_category_not_a_total_row():
    frame = pd.DataFrame({"item": ["luz", "agua"], "quitacao": ["total", "parcial"], "valor": [100.0, 200.0]})

    assert summarize_dataframe(frame).numeric[0].total == 300


def test_total_label_after_empty_cells_is_still_a_total_row():
    frame = pd.DataFrame(
        {"data": ["01/10/2026", None], "item": ["luz", "Total"], "valor": [100.0, 100.0]}
    )

    assert summarize_dataframe(frame).numeric[0].total == 100
