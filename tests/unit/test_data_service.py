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
