
import pytest

from transposition_table import (
    Bound,
    TTEntry,
    score_to_tt,
    score_from_tt,
    classify_bound,
    probe_score,
)


MATE_THRESHOLD = 99_000


@pytest.mark.parametrize(
    "score",
    [-98000, -900, -100, 0, 100, 900, 98000],
)
def test_normal_scores_unchanged(score):

    assert score_to_tt(
        score, 5, MATE_THRESHOLD
    ) == score

    assert score_from_tt(
        score, 5, MATE_THRESHOLD
    ) == score


@pytest.mark.parametrize("ply", [0, 1, 5, 20])
def test_winning_mate_normalisation(ply):

    score = 100_000 - ply - 3

    stored = score_to_tt(
        score, ply, MATE_THRESHOLD
    )

    assert stored == 99_997

    assert score_from_tt(
        stored, ply, MATE_THRESHOLD
    ) == score


@pytest.mark.parametrize("ply", [0, 1, 5, 20])
def test_losing_mate_normalisation(ply):

    score = -100_000 + ply + 3

    stored = score_to_tt(
        score, ply, MATE_THRESHOLD
    )

    assert stored == -99_997

    assert score_from_tt(
        stored, ply, MATE_THRESHOLD
    ) == score


def test_winning_mate_at_different_ply():

    stored = score_to_tt(
        99_995, 3, MATE_THRESHOLD
    )

    restored = score_from_tt(
        stored, 7, MATE_THRESHOLD
    )

    assert stored == 99_998
    assert restored == 99_991


def test_losing_mate_at_different_ply():

    stored = score_to_tt(
        -99_995, 3, MATE_THRESHOLD
    )

    restored = score_from_tt(
        stored, 7, MATE_THRESHOLD
    )

    assert stored == -99_998
    assert restored == -99_991


@pytest.mark.parametrize(
    "score,expected",
    [
        (50, Bound.UPPER),
        (100, Bound.UPPER),
        (101, Bound.EXACT),
        (350, Bound.EXACT),
        (499, Bound.EXACT),
        (500, Bound.LOWER),
        (600, Bound.LOWER),
    ],
)
def test_bound_classification(score, expected):

    assert classify_bound(
        score, 100, 500
    ) == expected


def make_entry(
    depth=3,
    score=350,
    bound=Bound.EXACT,
):
    return TTEntry(
        key=123,
        depth=depth,
        score=score,
        bound=bound,
    )


def test_probe_missing_entry():

    assert probe_score(
        None, 3, 100, 500, 0, MATE_THRESHOLD
    ) is None


@pytest.mark.parametrize("depth", [1, 2, 4, 5])
def test_probe_rejects_different_depth(depth):

    entry = make_entry(depth=depth)

    assert probe_score(
        entry, 3, 100, 500, 0, MATE_THRESHOLD
    ) is None


def test_probe_exact_score():

    entry = make_entry()

    assert probe_score(
        entry, 3, 100, 500, 0, MATE_THRESHOLD
    ) == 350


@pytest.mark.parametrize(
    "score,expected",
    [
        (499, None),
        (500, 500),
        (600, 600),
    ],
)
def test_probe_lower_bound(score, expected):

    entry = make_entry(
        score=score,
        bound=Bound.LOWER,
    )

    assert probe_score(
        entry, 3, 100, 500, 0, MATE_THRESHOLD
    ) == expected


@pytest.mark.parametrize(
    "score,expected",
    [
        (50, 50),
        (100, 100),
        (101, None),
    ],
)
def test_probe_upper_bound(score, expected):

    entry = make_entry(
        score=score,
        bound=Bound.UPPER,
    )

    assert probe_score(
        entry, 3, 100, 500, 0, MATE_THRESHOLD
    ) == expected


def test_probe_restores_mate_distance():

    entry = make_entry(score=99_998)

    assert probe_score(
        entry,
        3,
        -100_000,
        100_000,
        7,
        MATE_THRESHOLD,
    ) == 99_991


def test_probe_normalises_before_bound_check():

    entry = make_entry(
        score=99_998,
        bound=Bound.LOWER,
    )

    # Actual score at ply 7 is 99,991,
    # which is below beta.

    assert probe_score(
        entry,
        3,
        99_000,
        99_995,
        7,
        MATE_THRESHOLD,
    ) is None


def test_probe_losing_mate_before_bound_check():

    entry = make_entry(
        score=-99_998,
        bound=Bound.UPPER,
    )

    # Actual score at ply 7 is -99,991,
    # which is above alpha.

    assert probe_score(
        entry,
        3,
        -99_995,
        -99_000,
        7,
        MATE_THRESHOLD,
    ) is None
