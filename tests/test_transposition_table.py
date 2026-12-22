
import pytest

from dataclasses import FrozenInstanceError

from transposition_table import (
    Bound,
    TTEntry,
    TranspositionTable,
)


def make_entry(
    key=1,
    depth=3,
    score=100,
    bound=Bound.EXACT,
    best_move=None,
):
    return TTEntry(
        key=key,
        depth=depth,
        score=score,
        bound=bound,
        best_move=best_move,
    )


def test_empty_table():

    table = TranspositionTable()

    assert len(table) == 0


def test_missing_key():

    table = TranspositionTable()

    assert table.get(123) is None


def test_store_and_retrieve():

    table = TranspositionTable()

    entry = make_entry()

    assert table.store(entry) is True
    assert table.get(1) == entry
    assert len(table) == 1


@pytest.mark.parametrize(
    "bound",
    [
        Bound.EXACT,
        Bound.LOWER,
        Bound.UPPER,
    ],
)
def test_preserves_bound_type(bound):

    table = TranspositionTable()

    table.store(make_entry(bound=bound))

    assert table.get(1).bound == bound


def test_preserves_best_move():

    table = TranspositionTable()

    table.store(
        make_entry(best_move="e2e4")
    )

    assert table.get(1).best_move == "e2e4"


def test_multiple_positions():

    table = TranspositionTable()

    table.store(make_entry(key=1, score=100))
    table.store(make_entry(key=2, score=200))

    assert len(table) == 2

    assert table.get(1).score == 100
    assert table.get(2).score == 200


def test_deeper_entry_replaces_shallower():

    table = TranspositionTable()

    table.store(make_entry(depth=2))

    assert table.store(
        make_entry(depth=4, score=200)
    ) is True

    assert table.get(1).depth == 4
    assert table.get(1).score == 200


def test_shallower_entry_does_not_replace_deeper():

    table = TranspositionTable()

    table.store(make_entry(depth=5))

    assert table.store(
        make_entry(depth=2, score=200)
    ) is False

    assert table.get(1).depth == 5
    assert table.get(1).score == 100


@pytest.mark.parametrize(
    "bound",
    [Bound.LOWER, Bound.UPPER],
)
def test_exact_entry_preferred_at_equal_depth(bound):

    table = TranspositionTable()

    table.store(
        make_entry(depth=3, bound=Bound.EXACT)
    )

    assert table.store(
        make_entry(depth=3, bound=bound)
    ) is False

    assert table.get(1).bound == Bound.EXACT


@pytest.mark.parametrize(
    "bound",
    [Bound.LOWER, Bound.UPPER],
)
def test_exact_entry_replaces_bound_at_equal_depth(bound):

    table = TranspositionTable()

    table.store(make_entry(bound=bound))

    assert table.store(
        make_entry(bound=Bound.EXACT)
    ) is True

    assert table.get(1).bound == Bound.EXACT


def test_deeper_bound_replaces_shallower_exact():

    table = TranspositionTable()

    table.store(
        make_entry(depth=2, bound=Bound.EXACT)
    )

    assert table.store(
        make_entry(depth=4, bound=Bound.LOWER)
    ) is True

    assert table.get(1).depth == 4
    assert table.get(1).bound == Bound.LOWER


def test_replacement_does_not_increase_size():

    table = TranspositionTable()

    table.store(make_entry(depth=2))
    table.store(make_entry(depth=3))

    assert len(table) == 1


def test_capacity_limit():

    table = TranspositionTable(max_entries=3)

    for key in range(10):

        table.store(make_entry(key=key))

        assert len(table) <= 3

    assert len(table) == 3


def test_fifo_eviction():

    table = TranspositionTable(max_entries=2)

    table.store(make_entry(key=1))
    table.store(make_entry(key=2))
    table.store(make_entry(key=3))

    assert table.get(1) is None

    assert table.get(2) is not None
    assert table.get(3) is not None


def test_update_at_capacity_does_not_evict():

    table = TranspositionTable(max_entries=2)

    table.store(make_entry(key=1, depth=2))
    table.store(make_entry(key=2))

    table.store(make_entry(key=1, depth=4))

    assert len(table) == 2

    assert table.get(1).depth == 4
    assert table.get(2) is not None


def test_capacity_of_one():

    table = TranspositionTable(max_entries=1)

    table.store(make_entry(key=1))
    table.store(make_entry(key=2))

    assert len(table) == 1
    assert table.get(1) is None
    assert table.get(2) is not None


@pytest.mark.parametrize("capacity", [0, -1])
def test_invalid_capacity(capacity):

    with pytest.raises(ValueError):

        TranspositionTable(
            max_entries=capacity
        )


def test_clear_table():

    table = TranspositionTable()

    table.store(make_entry(key=1))
    table.store(make_entry(key=2))

    table.clear()

    assert len(table) == 0

    assert table.get(1) is None
    assert table.get(2) is None


def test_entry_is_immutable():

    entry = make_entry()

    with pytest.raises(FrozenInstanceError):

        entry.score = 500


def test_supports_64_bit_zobrist_key():

    table = TranspositionTable()

    key = (1 << 64) - 1

    table.store(make_entry(key=key))

    assert table.get(key).key == key
