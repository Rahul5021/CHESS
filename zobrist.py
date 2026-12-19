
import random


PIECES = (
    "wp", "wN", "wB", "wR", "wQ", "wK",
    "bp", "bN", "bB", "bR", "bQ", "bK",
)

# A fixed seed ensures reproducible hash tables.
SEED = 42

_rng = random.Random(SEED)


PIECE_KEYS = {
    piece: tuple(
        _rng.getrandbits(64)
        for _ in range(64)
    )
    for piece in PIECES
}


SIDE_TO_MOVE_KEY = _rng.getrandbits(64)


CASTLING_KEYS = {
    "wks": _rng.getrandbits(64),
    "wqs": _rng.getrandbits(64),
    "bks": _rng.getrandbits(64),
    "bqs": _rng.getrandbits(64),
}


EN_PASSANT_KEYS = tuple(
    _rng.getrandbits(64)
    for _ in range(8)
)


def compute_zobrist_hash(gs):
    position_hash = 0

    # Piece-square information.
    for row in range(8):
        for col in range(8):
            piece = gs.board[row][col]

            if piece != "--":
                square = row * 8 + col

                position_hash ^= (
                    PIECE_KEYS[piece][square]
                )

    # Side to move.
    if not gs.whiteToMove:
        position_hash ^= SIDE_TO_MOVE_KEY

    # Castling rights.
    rights = gs.currentCastleRights

    if rights.wks:
        position_hash ^= CASTLING_KEYS["wks"]

    if rights.wqs:
        position_hash ^= CASTLING_KEYS["wqs"]

    if rights.bks:
        position_hash ^= CASTLING_KEYS["bks"]

    if rights.bqs:
        position_hash ^= CASTLING_KEYS["bqs"]

    # Only legally available en passant affects identity.
    en_passant = gs.get_legal_en_passant_target()

    if en_passant:
        _, col = en_passant

        position_hash ^= EN_PASSANT_KEYS[col]

    return position_hash
