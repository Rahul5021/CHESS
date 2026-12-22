
from dataclasses import dataclass
from enum import Enum


class Bound(Enum):
    EXACT = "exact"
    LOWER = "lower"
    UPPER = "upper"


@dataclass(frozen=True, slots=True)
class TTEntry:
    key: object
    depth: int
    score: int
    bound: Bound
    best_move: object = None


class TranspositionTable:

    def __init__(self, max_entries=100_000):

        if max_entries < 1:
            raise ValueError(
                "Table capacity must be at least 1"
            )

        self.max_entries = max_entries
        self.entries = {}

    def get(self, key):

        return self.entries.get(key)

    def store(self, entry):

        existing = self.entries.get(entry.key)

        if existing is not None:

            # Preserve deeper search results.
            if existing.depth > entry.depth:
                return False

            # Prefer exact results at equal depth.
            if (
                existing.depth == entry.depth
                and existing.bound == Bound.EXACT
                and entry.bound != Bound.EXACT
            ):
                return False

        elif len(self.entries) >= self.max_entries:

            # Initial replacement policy: FIFO.
            oldest_key = next(iter(self.entries))

            del self.entries[oldest_key]

        self.entries[entry.key] = entry

        return True

    def clear(self):

        self.entries.clear()

    def __len__(self):

        return len(self.entries)
    


def score_to_tt(score, ply, mate_threshold):
    """Convert a root-relative score to a TT score."""

    if score >= mate_threshold:
        return score + ply

    if score <= -mate_threshold:
        return score - ply

    return score


def score_from_tt(score, ply, mate_threshold):
    """Convert a TT score to a root-relative score."""

    if score >= mate_threshold:
        return score - ply

    if score <= -mate_threshold:
        return score + ply

    return score



def classify_bound(score, original_alpha, original_beta):
    """Classify a fail-soft alpha-beta search result."""

    if score <= original_alpha:
        return Bound.UPPER

    if score >= original_beta:
        return Bound.LOWER

    return Bound.EXACT


def probe_score(
    entry,
    depth,
    alpha,
    beta,
    ply,
    mate_threshold,
):
    """Return a usable cached score, or None."""

    if entry is None:
        return None

    # Preserve exact fixed-depth search semantics.
    if entry.depth != depth:
        return None

    score = score_from_tt(
        entry.score,
        ply,
        mate_threshold,
    )

    if entry.bound == Bound.EXACT:
        return score

    if entry.bound == Bound.LOWER:
        if score >= beta:
            return score

    if entry.bound == Bound.UPPER:
        if score <= alpha:
            return score

    return None


def build_search_key(gs):
    """
    Construct an immutable, draw-aware search key.

    Includes exact position identity to protect
    against Zobrist hash collisions.
    """

    return (
        gs.zobrist_hash,
        gs.get_position_key(),
        gs.halfmove_clock,
        frozenset(gs.position_counts.items()),
    )
    


def move_to_key(move):
    """Convert a move into an immutable identity."""

    if move is None:
        return None

    return (
        move.start_row,
        move.start_cols,
        move.end_row,
        move.end_cols,
        move.promotion_choice,
    )

