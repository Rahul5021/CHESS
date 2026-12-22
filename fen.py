
from chess_engine import GameState, CastleRights


STARTING_FEN = (
    "rnbqkbnr/pppppppp/8/8/8/8/"
    "PPPPPPPP/RNBQKBNR w KQkq - 0 1"
)


def load_fen(fen: str) -> GameState:
    fields = fen.strip().split()

    if len(fields) != 6:
        raise ValueError("FEN must contain six fields.")

    placement, turn, castling, en_passant, halfmove, fullmove = fields

    gs = GameState()
    board = []

    ranks = placement.split("/")

    if len(ranks) != 8:
        raise ValueError("FEN must contain eight ranks.")

    for rank in ranks:
        row = []

        for char in rank:
            if char in "12345678":
                row.extend(["--"] * int(char))

            elif char in "prnbqkPRNBQK":
                colour = "w" if char.isupper() else "b"
                piece = "p" if char.lower() == "p" else char.upper()

                row.append(colour + piece)

            else:
                raise ValueError(f"Invalid FEN character: {char}")

        if len(row) != 8:
            raise ValueError("Each rank must contain eight squares.")

        board.append(row)

    gs.board = board

    if turn not in ("w", "b"):
        raise ValueError("Invalid active colour.")

    gs.whiteToMove = turn == "w"

    for colour, attribute in (
        ("w", "whiteKingLocation"),
        ("b", "blackKingLocation"),
    ):
        locations = [
            (r, c)
            for r in range(8)
            for c in range(8)
            if board[r][c] == colour + "K"
        ]

        if len(locations) != 1:
            raise ValueError("Each colour must have exactly one king.")

        setattr(gs, attribute, locations[0])

    if castling != "-" and (
        any(c not in "KQkq" for c in castling)
        or len(set(castling)) != len(castling)
    ):
        raise ValueError("Invalid castling rights.")

    gs.currentCastleRights = CastleRights(
        "K" in castling,
        "k" in castling,
        "Q" in castling,
        "q" in castling,
    )

    gs.castleRightsLog = [
        CastleRights(
            "K" in castling,
            "k" in castling,
            "Q" in castling,
            "q" in castling,
        )
    ]

    if en_passant == "-":
        gs.enPassantPossible = ()
    else:
        if (
            len(en_passant) != 2
            or en_passant[0] not in "abcdefgh"
            or en_passant[1] != ("6" if gs.whiteToMove else "3")
        ):
            raise ValueError("Invalid en passant square.")

        gs.enPassantPossible = (
            8 - int(en_passant[1]),
            "abcdefgh".index(en_passant[0]),
        )

    gs.enPassantLog = [gs.enPassantPossible]

    gs.halfmove_clock = int(halfmove)
    gs.fullmove_number = int(fullmove)

    if gs.halfmove_clock < 0 or gs.fullmove_number < 1:
        raise ValueError("Invalid move counters.")
    
    gs.move_counter_log = [
    (gs.halfmove_clock, gs.fullmove_number)
]
    gs.initialise_position_history()

    gs.initialise_zobrist_hash()
    return gs
