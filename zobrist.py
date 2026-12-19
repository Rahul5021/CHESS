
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


def piece_square_hash(piece, row, col):
    if piece == "--":
        return 0

    return PIECE_KEYS[piece][row * 8 + col]


def castling_hash(rights):
    value = 0

    if rights.wks:
        value ^= CASTLING_KEYS["wks"]

    if rights.wqs:
        value ^= CASTLING_KEYS["wqs"]

    if rights.bks:
        value ^= CASTLING_KEYS["bks"]

    if rights.bqs:
        value ^= CASTLING_KEYS["bqs"]

    return value


def en_passant_hash(target):
    if not target:
        return 0

    return EN_PASSANT_KEYS[target[1]]



def update_piece_hash(position_hash, move):
    colour = move.piece_moved[0]

    # Remove the moving piece from its origin.
    position_hash ^= piece_square_hash(
        move.piece_moved,
        move.start_row,
        move.start_cols,
    )

    # Remove captured piece.
    if move.is_en_passant_move:
        position_hash ^= piece_square_hash(
            move.piece_captured,
            move.start_row,
            move.end_cols,
        )

    elif move.piece_captured != "--":
        position_hash ^= piece_square_hash(
            move.piece_captured,
            move.end_row,
            move.end_cols,
        )

    # Determine the piece placed at the destination.
    destination_piece = move.piece_moved

    if move.is_pawn_promotion:
        destination_piece = (
            colour + move.promotion_choice
        )

    position_hash ^= piece_square_hash(
        destination_piece,
        move.end_row,
        move.end_cols,
    )

    # Update rook position during castling.
    if move.is_castle_move:
        row = move.start_row
        rook = colour + "R"

        if move.end_cols > move.start_cols:
            rook_start = 7
            rook_end = 5
        else:
            rook_start = 0
            rook_end = 3

        position_hash ^= piece_square_hash(
            rook, row, rook_start
        )

        position_hash ^= piece_square_hash(
            rook, row, rook_end
        )

    return position_hash

