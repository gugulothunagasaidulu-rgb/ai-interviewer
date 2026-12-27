from streamlit_app import format_category_score


def test_category_scores_display_the_100_point_maximum():
    assert [
        format_category_score(score) for score in (92, 87.5, 78, 100)
    ] == ["92 / 100", "87.5 / 100", "78 / 100", "100 / 100"]


def test_pending_category_score_still_displays_its_maximum():
    assert format_category_score("Evaluation Pending") == (
        "Evaluation Pending (out of 100)"
    )
