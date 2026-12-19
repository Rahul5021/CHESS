"""
This class is responsible for storing all the information about current state of chess game.
It is also responsible for determining the valid moves at the current state.
It will also keep the move log.
"""
from zobrist import (
    compute_zobrist_hash,
    update_piece_hash,
    castling_hash,
    en_passant_hash,
    SIDE_TO_MOVE_KEY,
)


class GameState:
    def __init__(self):
        self.board = [
            # board is a 8x8 2D list, each element of the list has two characters
            # the first character represents the color of piece "b" or "w"
            # the second character represent the type of piece
            # "--" empty space with no piece
            ["bR", "bN", "bB", "bQ", "bK", "bB", "bN", "bR"],
            ["bp", "bp", "bp", "bp", "bp", "bp", "bp", "bp"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["wp", "wp", "wp", "wp", "wp", "wp", "wp", "wp"],
            ["wR", "wN", "wB", "wQ", "wK", "wB", "wN", "wR"]
        ]

        self.moveFunctions = {"p": self.get_pawn_moves, "R": self.get_rook_moves, "N": self.get_knight_moves,
                              "B": self.get_bishop_moves, "Q": self.get_queen_moves, "K": self.get_king_moves}
        self.whiteToMove = True
        self.moveLog = []
        self.whiteKingLocation = (7, 4)
        self.blackKingLocation = (0, 4)
        self.inCheck = False
        self.pins = []
        self.checks = []
        self.killer_moves = set()
        self.checkMate = False
        self.staleMate = False
        self.isPieceCapture = False
        self.enPassantPossible = ()  # coordinates for the square where en passant capture is possible
        self.enPassantLog = [self.enPassantPossible]
        self.currentCastleRights = CastleRights(True, True, True, True)
        self.castleRightsLog = [CastleRights(self.currentCastleRights.wks, self.currentCastleRights.bks,
                                             self.currentCastleRights.wqs, self.currentCastleRights.bqs)]
        self.halfmove_clock = 0
        self.fullmove_number = 1

        self.move_counter_log = [
            (self.halfmove_clock, self.fullmove_number)
        ]
        self.initialise_position_history()
        self.initialise_zobrist_hash()
        
    
    def record_position(self):
        key = self.get_position_key()

        self.position_history.append(key)

        self.position_counts[key] = (
            self.position_counts.get(key, 0) + 1
        )
        
    
    def initialise_zobrist_hash(self):
        self.zobrist_hash = compute_zobrist_hash(self)

        self.zobrist_hash_log = [
            self.zobrist_hash
        ]
        
    
    def remove_last_position(self):
        key = self.position_history.pop()

        self.position_counts[key] -= 1

        if self.position_counts[key] == 0:
            del self.position_counts[key]


    def get_repetition_count(self):
        key = self.position_history[-1]

        return self.position_counts.get(key, 0)


    def is_threefold_repetition(self):
        return self.get_repetition_count() >= 3


    def is_fivefold_repetition(self):
        return self.get_repetition_count() >= 5
    
    
    
    def get_game_status(self):
        valid_moves = self.get_valid_moves()

        status = {
            "game_over": False,
            "result": "*",
            "reason": None,
            "claimable_draws": [],
        }

        # Checkmate and stalemate take priority.
        if not valid_moves:
            status["game_over"] = True

            if self.inCheck:
                status["result"] = (
                    "0-1" if self.whiteToMove else "1-0"
                )
                status["reason"] = "checkmate"
            else:
                status["result"] = "1/2-1/2"
                status["reason"] = "stalemate"

            return status

        # Automatic draw conditions.
        if self.is_insufficient_material():
            status["reason"] = "insufficient_material"

        elif self.is_seventy_five_move_rule():
            status["reason"] = "seventy_five_move_rule"

        elif self.is_fivefold_repetition():
            status["reason"] = "fivefold_repetition"

        if status["reason"] is not None:
            status["game_over"] = True
            status["result"] = "1/2-1/2"

            return status

        # Claimable draw conditions.
        if self.is_fifty_move_rule():
            status["claimable_draws"].append(
                "fifty_move_rule"
            )

        if self.is_threefold_repetition():
            status["claimable_draws"].append(
                "threefold_repetition"
            )

        return status




    """
    Takes a move as a parameter and executes it, this won't work for castling, pawn promotion, en-passant
    """

    def make_move(self, move):
        # Remove old position metadata.
        position_hash = self.zobrist_hash

        position_hash ^= castling_hash(
            self.currentCastleRights
        )

        position_hash ^= en_passant_hash(
            self.get_legal_en_passant_target()
        )

        # Update affected piece-square values.
        position_hash = update_piece_hash(
            position_hash, move
        )
        self.board[move.end_row][move.end_cols] = move.piece_moved
        self.board[move.start_row][move.start_cols] = "--"
        self.moveLog.append(move)  # for the undo and click history
        self.whiteToMove = not self.whiteToMove  # swaps the player
        # update king's position
        if move.piece_moved == "wK":
            self.whiteKingLocation = (move.end_row, move.end_cols)
        elif move.piece_moved == "bK":
            self.blackKingLocation = (move.end_row, move.end_cols)

        # pawn promotion
        if move.is_pawn_promotion:
            self.board[move.end_row][move.end_cols] = (
                move.piece_moved[0] + move.promotion_choice
            )

        # update enPassantPossible variable
        if move.piece_moved[1] == 'p' and abs(move.start_row - move.end_row) == 2:  # only on 2 square advance
            self.enPassantPossible = ((move.start_row + move.end_row) // 2, move.end_cols)
        else:
            self.enPassantPossible = ()

        # en passant
        if move.is_en_passant_move:
            self.board[move.start_row][move.end_cols] = "--"  # capturing the pawn

        # castle move
        if move.is_castle_move:
            if move.end_cols - move.start_cols == 2:  # king side castle move
                self.board[move.end_row][move.end_cols - 1] = self.board[move.end_row][
                    move.end_cols + 1]  # moves the rook
                self.board[move.end_row][move.end_cols + 1] = "--"  # erases the old rook
            else:  # queen side castle move
                self.board[move.end_row][move.end_cols + 1] = self.board[move.end_row][
                    move.end_cols - 2]  # moves the rook
                self.board[move.end_row][move.end_cols - 2] = "--"  # erases the old rook

        self.enPassantLog.append(self.enPassantPossible)

        # update castling rights - whenever it is a king or rook move
        self.update_castle_rights(move)
        self.castleRightsLog.append(CastleRights(self.currentCastleRights.wks, self.currentCastleRights.bks,
                                                 self.currentCastleRights.wqs, self.currentCastleRights.bqs))
        if move.is_piece_capture:
            self.isPieceCapture = True
            
        # Update the halfmove clock.
        if move.piece_moved[1] == "p" or move.piece_captured != "--":
            self.halfmove_clock = 0
        else:
            self.halfmove_clock += 1

        # Increment the fullmove number after Black moves.
        if move.piece_moved[0] == "b":
            self.fullmove_number += 1

        # Save the updated counters.
        self.move_counter_log.append(
            (self.halfmove_clock, self.fullmove_number)
        )
        self.record_position()
        # Incorporate new position metadata.
        position_hash ^= castling_hash(
            self.currentCastleRights
        )

        position_hash ^= en_passant_hash(
            self.get_legal_en_passant_target()
        )

        # Switch side to move.
        position_hash ^= SIDE_TO_MOVE_KEY

        # Store the updated hash.
        self.zobrist_hash = position_hash

        self.zobrist_hash_log.append(
            self.zobrist_hash
        )


    def undo_move(self):
        if len(self.moveLog) != 0:  # make sure there is a move to undo
            self.remove_last_position()
            move = self.moveLog.pop()
            self.board[move.start_row][move.start_cols] = move.piece_moved
            self.board[move.end_row][move.end_cols] = move.piece_captured
            self.whiteToMove = not self.whiteToMove  # switch turns back
            # update king's position
            if move.piece_moved == "wK":
                self.whiteKingLocation = (move.start_row, move.start_cols)
            elif move.piece_moved == "bK":
                self.blackKingLocation = (move.start_row, move.start_cols)
            # undo en passant
            if move.is_en_passant_move:
                self.board[move.end_row][move.end_cols] = "--"  # leave landing square blank
                self.board[move.start_row][move.end_cols] = move.piece_captured
            self.enPassantLog.pop()
            self.enPassantPossible = self.enPassantLog[-1]
            # undo castling rights
            self.castleRightsLog.pop()  # get rid of new castle rights from the move we are undoing
            # set the current castle rights to the last one in the list
            castle_rights = self.castleRightsLog[-1]
            self.currentCastleRights = CastleRights(castle_rights.wks, castle_rights.bks,
                                                    castle_rights.wqs, castle_rights.bqs)
            # undo castle move
            if move.is_castle_move:
                if move.end_cols - move.start_cols == 2:  # king side castle move
                    self.board[move.end_row][move.end_cols + 1] = self.board[move.end_row][
                        move.end_cols - 1]  # moves the rook
                    self.board[move.end_row][move.end_cols - 1] = "--"  # erases the old rook
                else:  # queen side castle move
                    self.board[move.end_row][move.end_cols - 2] = self.board[move.end_row][
                        move.end_cols + 1]  # moves the rook
                    self.board[move.end_row][move.end_cols + 1] = "--"  # erases the old rook

            self.checkMate = False
            self.staleMate = False
            self.isPieceCapture = False
            
            
            # Remove the counters for the undone position.
            self.move_counter_log.pop()

            # Restore the previous position's counters.
            self.halfmove_clock, self.fullmove_number = (
                self.move_counter_log[-1]
            )
            self.zobrist_hash_log.pop()

            self.zobrist_hash = (
                self.zobrist_hash_log[-1]
            )


    """
    update the castle the rights given move
    """

    def update_castle_rights(self, move):
        if move.piece_moved == "wK":
            self.currentCastleRights.wks = False
            self.currentCastleRights.wqs = False
        elif move.piece_moved == "bK":
            self.currentCastleRights.bks = False
            self.currentCastleRights.bqs = False
        elif move.piece_moved == "wR":
            if move.start_row == 7:
                if move.start_cols == 0:  # left rook
                    self.currentCastleRights.wqs = False
                elif move.start_cols == 7:  # right rook
                    self.currentCastleRights.wks = False
        elif move.piece_moved == "bR":
            if move.start_row == 0:
                if move.start_cols == 0:  # left rook
                    self.currentCastleRights.bqs = False
                elif move.start_cols == 7:  # right rook
                    self.currentCastleRights.bks = False
        # # if rook is captured
        if move.piece_captured == "wR":
            if move.end_row == 7:
                if move.end_cols == 0:
                    self.currentCastleRights.wqs = False
                elif move.end_cols == 7:
                    self.currentCastleRights.wks = False
        elif move.piece_captured == "bR":
            if move.end_row == 0:
                if move.end_cols == 0:
                    self.currentCastleRights.bqs = False
                elif move.end_cols == 7:
                    self.currentCastleRights.bks = False

    ''' ALL MOVES CONSIDERING CHECKS'''

    def get_valid_moves(self):
        temp_en_passant_possible = self.enPassantPossible
        temp_castle_rights = CastleRights(self.currentCastleRights.wks, self.currentCastleRights.bks,
                                          self.currentCastleRights.wqs, self.currentCastleRights.bqs)
        # for log in self.castleRightsLog:
        #     print(log.wks, log.bks, log.wqs, log.bqs)
        # print()
        moves = []
        self.inCheck, self.pins, self.checks = self.check_for_pins_and_checks()
        if self.whiteToMove:
            king_row = self.whiteKingLocation[0]
            king_col = self.whiteKingLocation[1]
        else:
            king_row = self.blackKingLocation[0]
            king_col = self.blackKingLocation[1]
        if self.inCheck:
            if len(self.checks) == 1:  # only 1 check, block check or move king
                moves = self.get_all_possible_moves()
                # to block a check you must have a piece into one the squares between enemy and king
                check = self.checks[0]  # check information
                check_row = check[0]
                check_col = check[1]
                piece_checking = self.board[check_row][check_col]  # enemy piece causing the check
                valid_squares = []  # squares that pieces can move to
                if piece_checking[1] == 'N':
                    valid_squares = [(check_row, check_col)]
                else:
                    for i in range(1, 8):
                        #  check2 and check3 are check direction
                        valid_square = (king_row + check[2] * i, king_col + check[3] * i)
                        valid_squares.append(valid_square)
                        # once you get piece end checks
                        if valid_square[0] == check_row and valid_square[1] == check_col:
                            break
                # get rid of any moves that don't block or check king
                # go through backwards when you are removing elements from a list
                
                for i in range(len(moves) - 1, -1, -1):
                    move = moves[i]

                    if move.piece_moved[1] == "K":
                        continue

                    if move.is_en_passant_move:
                        if not self.is_en_passant_safe(move):
                            moves.pop(i)

                        continue

                    destination = (move.end_row, move.end_cols)

                    if destination not in valid_squares:
                        moves.pop(i)

            else:  # double check, king has to move
                self.get_king_moves(king_row, king_col, moves)
        else:  # not in check so all moves are fine
            moves = self.get_all_possible_moves()
        if len(moves) == 0:
            if self.inCheck:
                self.checkMate = True
            else:
                self.staleMate = True
        else:
            self.checkMate = False
            self.staleMate = False
        if self.whiteToMove:
            self.get_castle_moves(self.whiteKingLocation[0], self.whiteKingLocation[1], moves)
        else:
            self.get_castle_moves(self.blackKingLocation[0], self.blackKingLocation[1], moves)
        self.enPassantPossible = temp_en_passant_possible
        self.currentCastleRights = temp_castle_rights
        return moves

    
    def square_under_attack(self, row, col):
        enemy = "b" if self.whiteToMove else "w"
        return self.is_square_attacked(row, col, enemy)


    def is_square_attacked(self, row, col, attacker):
        # 1. Pawn attacks
        pawn_row = row + (1 if attacker == "w" else -1)

        for dc in (-1, 1):
            pawn_col = col + dc

            if 0 <= pawn_row < 8 and 0 <= pawn_col < 8:
                if self.board[pawn_row][pawn_col] == attacker + "p":
                    return True

        # 2. Knight attacks
        knight_offsets = (
            (-2, -1), (-2, 1),
            (-1, -2), (-1, 2),
            (1, -2), (1, 2),
            (2, -1), (2, 1),
        )

        for dr, dc in knight_offsets:
            r, c = row + dr, col + dc

            if 0 <= r < 8 and 0 <= c < 8:
                if self.board[r][c] == attacker + "N":
                    return True

        # 3. King attacks
        king_offsets = (
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1),           (0, 1),
            (1, -1),  (1, 0),  (1, 1),
        )

        for dr, dc in king_offsets:
            r, c = row + dr, col + dc

            if 0 <= r < 8 and 0 <= c < 8:
                if self.board[r][c] == attacker + "K":
                    return True

        # 4. Rook, bishop and queen attacks
        directions = (
            (-1, 0), (1, 0),
            (0, -1), (0, 1),
            (-1, -1), (-1, 1),
            (1, -1), (1, 1),
        )

        for dr, dc in directions:
            r, c = row + dr, col + dc

            while 0 <= r < 8 and 0 <= c < 8:
                piece = self.board[r][c]

                if piece != "--":
                    if piece[0] == attacker:
                        piece_type = piece[1]

                        if piece_type == "Q":
                            return True

                        is_diagonal = dr != 0 and dc != 0

                        if is_diagonal and piece_type == "B":
                            return True

                        if not is_diagonal and piece_type == "R":
                            return True

                    # Any occupied square blocks the ray.
                    break

                r += dr
                c += dc

        return False
    
    def is_fifty_move_rule(self):
        return self.halfmove_clock >= 100


    def is_seventy_five_move_rule(self):
        return self.halfmove_clock >= 150
    
    
    def get_legal_en_passant_target(self):
        if not self.enPassantPossible:
            return ()

        target_row, target_col = self.enPassantPossible

        colour = "w" if self.whiteToMove else "b"
        enemy = "b" if self.whiteToMove else "w"

        # Determine the capturing pawn's starting row.
        pawn_row = target_row + (1 if colour == "w" else -1)

        # Validate the target square and captured pawn.
        if not (0 <= pawn_row < 8 and
                0 <= target_row < 8 and
                0 <= target_col < 8):
            return ()

        if target_row != (2 if colour == "w" else 5):
            return ()

        if self.board[target_row][target_col] != "--":
            return ()

        if self.board[pawn_row][target_col] != enemy + "p":
            return ()

        # Check both possible capturing pawns.
        for pawn_col in (target_col - 1, target_col + 1):

            if not 0 <= pawn_col < 8:
                continue

            if self.board[pawn_row][pawn_col] != colour + "p":
                continue

            move = Move(
                (pawn_row, pawn_col),
                (target_row, target_col),
                self.board,
                is_en_passant_move=True,
            )

            if self.is_en_passant_safe(move):
                return self.enPassantPossible

        return ()
    
    def initialise_position_history(self):
        key = self.get_position_key()

        self.position_history = [key]
        self.position_counts = {key: 1}
    
    
    
    def get_position_key(self):
        # Convert the mutable board into an immutable tuple.
        board_key = tuple(map(tuple, self.board))

        # Preserve all four castling rights.
        castling_key = (
            self.currentCastleRights.wks,
            self.currentCastleRights.bks,
            self.currentCastleRights.wqs,
            self.currentCastleRights.bqs,
        )

        # Include only legally available en passant targets.
        en_passant_key = self.get_legal_en_passant_target()

        return (
            board_key,
            self.whiteToMove,
            castling_key,
            en_passant_key,
        )




    """ALL MOVES NOT CONSIDERING CHECKS"""

    def get_all_possible_moves(self):
        moves = []
        for row in range(len(self.board)):
            for cols in range(len(self.board[row])):
                turn = self.board[row][cols][0]
                if (turn == 'w' and self.whiteToMove) or (turn == 'b' and not self.whiteToMove):
                    piece = self.board[row][cols][1]
                    self.moveFunctions[piece](row, cols, moves)  # calls the function based on the piece type
        return moves
    
    def add_pawn_move(self, start_sq, end_sq, moves):
        piece = self.board[start_sq[0]][start_sq[1]]

        is_promotion = (
            (piece == "wp" and end_sq[0] == 0)
            or
            (piece == "bp" and end_sq[0] == 7)
        )

        if is_promotion:
            for promotion in ("Q", "R", "B", "N"):
                moves.append(
                    Move(
                        start_sq,
                        end_sq,
                        self.board,
                        promotion_choice=promotion,
                    )
                )
        else:
            moves.append(Move(start_sq, end_sq, self.board))
            

    def is_en_passant_safe(self, move):
        start_row = move.start_row
        start_col = move.start_cols
        end_row = move.end_row
        end_col = move.end_cols

        moving_piece = self.board[start_row][start_col]
        captured_piece = self.board[start_row][end_col]
        destination_piece = self.board[end_row][end_col]

        colour = moving_piece[0]
        enemy = "b" if colour == "w" else "w"

        king_row, king_col = (
            self.whiteKingLocation
            if colour == "w"
            else self.blackKingLocation
        )

        # Temporarily simulate the capture.
        self.board[start_row][start_col] = "--"
        self.board[start_row][end_col] = "--"
        self.board[end_row][end_col] = moving_piece

        try:
            return not self.is_square_attacked(
                king_row,
                king_col,
                enemy,
            )

        finally:
            # Restore the original board.
            self.board[start_row][start_col] = moving_piece
            self.board[start_row][end_col] = captured_piece
            self.board[end_row][end_col] = destination_piece
            
    

    def is_insufficient_material(self):
        minor_pieces = []
        bishop_colours = set()

        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]

                # Ignore empty squares and kings.
                if piece == "--" or piece[1] == "K":
                    continue

                piece_type = piece[1]

                # These pieces provide potential mating material.
                if piece_type in ("p", "R", "Q"):
                    return False

                minor_pieces.append(piece_type)

                if piece_type == "B":
                    bishop_colours.add((row + col) % 2)

        # King vs King.
        if len(minor_pieces) == 0:
            return True

        # King and Bishop/Knight vs King.
        if len(minor_pieces) == 1:
            return True

        # All remaining pieces are bishops on
        # squares of the same colour.
        if all(piece == "B" for piece in minor_pieces):
            return len(bishop_colours) == 1

        return False



    '''Get all the pawn moves'''

    def get_pawn_moves(self, row, cols, moves):
        piece_pinned = False
        pin_direction = ()
        for i in range(len(self.pins) - 1, -1, -1):
            if self.pins[i][0] == row and self.pins[i][1] == cols:
                piece_pinned = True
                pin_direction = (self.pins[i][2], self.pins[i][3])
                self.pins.remove(self.pins[i])
                break
        if self.whiteToMove:  # white pawn moves
            if self.board[row - 1][cols] == "--":  # 1 square advance
                if not piece_pinned or pin_direction == (-1, 0):
                    self.add_pawn_move((row, cols), (row - 1, cols), moves)
                    if row == 6 and self.board[row - 2][cols] == "--":  # 2 squares advance
                        moves.append(Move((row, cols), (row - 2, cols), self.board))
            if cols - 1 >= 0:  # captures to the left
                if not piece_pinned or pin_direction == (-1, -1):
                    if self.board[row - 1][cols - 1][0] == 'b':  # enemy piece to capture
                        self.add_pawn_move((row, cols), (row - 1, cols - 1), moves)
                    if (row - 1, cols - 1) == self.enPassantPossible:
                        move = Move((row, cols), (row - 1, cols - 1), self.board, is_en_passant_move=True)
                        if self.is_en_passant_safe(move):
                            moves.append(move)
                        

            if cols + 1 <= 7:  # captures to the right
                if not piece_pinned or pin_direction == (-1, 1):
                    if self.board[row - 1][cols + 1][0] == 'b':
                        self.add_pawn_move((row, cols), (row - 1, cols + 1), moves)
                    if (row - 1, cols + 1) == self.enPassantPossible:
                        move = Move((row, cols), (row - 1, cols + 1), self.board, is_en_passant_move=True)
                        if self.is_en_passant_safe(move):
                            moves.append(move)
        else:  # black pawn moves
            if self.board[row + 1][cols] == "--":  # 1 square advance
                if not piece_pinned or pin_direction == (1, 0):
                    self.add_pawn_move((row, cols), (row + 1, cols), moves)
                    if row == 1 and self.board[row + 2][cols] == "--":  # 2 square advance
                        moves.append(Move((row, cols), (row + 2, cols), self.board))
            if cols - 1 >= 0:  # captures to right
                if not piece_pinned or pin_direction == (1, -1):
                    if self.board[row + 1][cols - 1][0] == 'w':  # enemy piece to capture
                        self.add_pawn_move((row, cols), (row + 1, cols - 1), moves)
                    if (row + 1, cols - 1) == self.enPassantPossible:
                        move = Move((row, cols), (row + 1, cols - 1), self.board, is_en_passant_move=True)
                        if self.is_en_passant_safe(move):
                            moves.append(move)
            if cols + 1 <= 7:  # captures to the left
                if not piece_pinned or pin_direction == (1, 1):
                    if self.board[row + 1][cols + 1][0] == 'w':  # enemy piece to capture
                        self.add_pawn_move((row, cols), (row + 1, cols + 1), moves)
                    if (row + 1, cols + 1) == self.enPassantPossible:
                        move = Move((row, cols), (row + 1, cols + 1), self.board, is_en_passant_move=True)
                        if self.is_en_passant_safe(move):
                            moves.append(move)

    '''Get all the rook moves'''

    def get_rook_moves(self, row, cols, moves):
        piece_pinned = False
        pin_direction = ()
        for i in range(len(self.pins) - 1, -1, -1):
            if self.pins[i][0] == row and self.pins[i][1] == cols:
                piece_pinned = True
                pin_direction = (self.pins[i][2], self.pins[i][3])
                # can't remove queen from pin on rook moves, only remove it on bishop moves
                # if self.board[row][cols][1] != 'Q':
                #     self.pins.remove(self.pins[i])
                break
        directions = ((-1, 0), (0, -1), (1, 0), (0, 1))
        enemy_color = 'b' if self.whiteToMove else 'w'
        for d in directions:
            for i in range(1, 8):
                end_row = row + d[0] * i
                end_column = cols + d[1] * i
                if 0 <= end_row < 8 and 0 <= end_column < 8:  # on board
                    if not piece_pinned or pin_direction == d or pin_direction == (-d[0], -d[1]):
                        end_piece = self.board[end_row][end_column]
                        if end_piece == "--":  # empty space valid
                            moves.append(Move((row, cols), (end_row, end_column), self.board))
                        elif end_piece[0] == enemy_color:  # enemy piece valid
                            moves.append(Move((row, cols), (end_row, end_column), self.board))
                            break
                        else:  # friendly and not empty piece valid
                            break
                else:  # off board
                    break

    '''Get all the knight moves'''

    def get_knight_moves(self, row, cols, moves):
        piece_pinned = False
        for i in range(len(self.pins) - 1, -1, -1):
            if self.pins[i][0] == row and self.pins[i][1] == cols:
                piece_pinned = True
                self.pins.remove(self.pins[i])
                break
        knight_moves = ((-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1))
        ally_color = "w" if self.whiteToMove else "b"
        for k in knight_moves:
            end_row = row + k[0]
            end_column = cols + k[1]
            if 0 <= end_row < 8 and 0 <= end_column < 8:  # on board
                if not piece_pinned:
                    end_piece = self.board[end_row][end_column]
                    if end_piece[0] != ally_color:  # enemy piece or empty space
                        moves.append(Move((row, cols), (end_row, end_column), self.board))

    '''Get all the bishop moves'''

    def get_bishop_moves(self, row, cols, moves):
        piece_pinned = False
        pin_direction = ()
        for i in range(len(self.pins) - 1, -1, -1):
            if self.pins[i][0] == row and self.pins[i][1] == cols:
                piece_pinned = True
                pin_direction = (self.pins[i][2], self.pins[i][3])
                self.pins.remove(self.pins[i])
                break
        directions = ((-1, 1), (1, 1), (1, -1), (-1, -1))
        enemy_color = 'b' if self.whiteToMove else 'w'
        for d in directions:
            for i in range(1, 8):
                end_row = row + d[0] * i
                end_column = cols + d[1] * i
                if 0 <= end_row < 8 and 0 <= end_column < 8:  # on board
                    if not piece_pinned or pin_direction == d or pin_direction == (-d[0], -d[1]):
                        end_piece = self.board[end_row][end_column]
                        if end_piece == "--":  # empty space valid
                            moves.append(Move((row, cols), (end_row, end_column), self.board))
                        elif end_piece[0] == enemy_color:  # enemy piece valid
                            moves.append(Move((row, cols), (end_row, end_column), self.board))
                            break
                        else:  # friendly and not empty piece valid
                            break
                else:  # off board
                    break

    '''Get all the queen moves'''

    # def get_queen_moves(self, row, cols, moves):
    #     self.get_bishop_moves(row, cols, moves)
    #     self.get_rook_moves(row, cols, moves)
    def get_queen_moves(self, row, cols, moves):
        piece_pinned = False
        pin_direction = ()
        for i in range(len(self.pins) - 1, -1, -1):
            if self.pins[i][0] == row and self.pins[i][1] == cols:
                piece_pinned = True
                pin_direction = (self.pins[i][2], self.pins[i][3])
                if self.board[row][cols][1] != 'Q':
                    self.pins.remove(self.pins[i])
                break

        directions = ((-1, 0), (0, -1), (1, 0), (0, 1), (-1, 1), (1, 1), (1, -1), (-1, -1))
        enemy_color = 'b' if self.whiteToMove else 'w'

        for d in directions:
            for i in range(1, 8):
                end_row = row + d[0] * i
                end_column = cols + d[1] * i
                if 0 <= end_row < 8 and 0 <= end_column < 8:  # on board
                    if not piece_pinned or pin_direction == d or pin_direction == (-d[0], -d[1]):
                        end_piece = self.board[end_row][end_column]
                        if end_piece == "--":  # empty space valid
                            moves.append(Move((row, cols), (end_row, end_column), self.board))
                        elif end_piece[0] == enemy_color:  # enemy piece valid
                            moves.append(Move((row, cols), (end_row, end_column), self.board))
                            break
                        else:  # friendly and not empty piece valid
                            break
                else:  # off board
                    break

    '''Get all the king moves'''

    def get_king_moves(self, row, cols, moves):
        king_row_moves = (-1, -1, -1, 0, 0, 1, 1, 1)
        king_col_moves = (-1, 0, 1, -1, 1, -1, 0, 1)
        ally_color = "w" if self.whiteToMove else "b"
        for i in range(8):
            end_row = row + king_row_moves[i]
            end_column = cols + king_col_moves[i]
            if 0 <= end_row < 8 and 0 <= end_column < 8:  # on board
                end_piece = self.board[end_row][end_column]
                if end_piece[0] != ally_color:  # empty or enemy piece
                    # place king on end square and check for checks
                    if ally_color == 'w':
                        self.whiteKingLocation = (end_row, end_column)
                    else:
                        self.blackKingLocation = (end_row, end_column)
                    in_check, pins, checks, = self.check_for_pins_and_checks()
                    if not in_check:
                        moves.append(Move((row, cols), (end_row, end_column), self.board))
                    # place king back on original position
                    if ally_color == 'w':
                        self.whiteKingLocation = (row, cols)
                    else:
                        self.blackKingLocation = (row, cols)

    """
    Returns if the player is in check, a list of pins and a list of checks
    """

    def check_for_pins_and_checks(self):
        pins = []
        checks = []
        in_check = False
        if self.whiteToMove:
            enemy_color = 'b'
            ally_color = 'w'
            start_row = self.whiteKingLocation[0]
            start_col = self.whiteKingLocation[1]
        else:
            enemy_color = 'w'
            ally_color = 'b'
            start_row = self.blackKingLocation[0]
            start_col = self.blackKingLocation[1]
        directions = ((-1, 0), (0, -1), (1, 0), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1))
        for j in range(len(directions)):
            d = directions[j]
            possible_pins = ()
            for i in range(1, 8):
                end_row = start_row + d[0] * i
                end_col = start_col + d[1] * i
                if 0 <= end_row < 8 and 0 <= end_col < 8:
                    end_piece = self.board[end_row][end_col]
                    if end_piece[0] == ally_color and end_piece[1] != 'K':
                        if possible_pins == ():
                            possible_pins = (end_row, end_col, d[0], d[1])
                        else:
                            break
                    elif end_piece[0] == enemy_color:
                        piece_type = end_piece[1]
                        if (0 <= j <= 3 and piece_type == 'R') or \
                                (4 <= j <= 7 and piece_type == 'B') or \
                                (i == 1 and piece_type == 'p' and
                                 ((enemy_color == 'w' and 6 <= j <= 7) or (enemy_color == 'b' and 4 <= j <= 5))) or \
                                (piece_type == 'Q' and 0 <= j <= 7) or (i == 1 and piece_type == 'K'):
                            if possible_pins == ():
                                in_check = True
                                checks.append((end_row, end_col, d[0], d[1]))
                                break
                            else:
                                pins.append(possible_pins)
                                break
                        else:
                            break
                else:
                    break

        knight_moves = ((-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1))
        for k in knight_moves:
            end_row = start_row + k[0]
            end_col = start_col + k[1]
            if 0 <= end_row < 8 and 0 <= end_col < 8:
                end_piece = self.board[end_row][end_col]
                if end_piece[0] == enemy_color and end_piece[1] == 'N':
                    in_check = True
                    checks.append((end_row, end_col, k[0], k[1]))
        return in_check, pins, checks

    """
    Generate all valid castle moves for the king at (row, cols) and add them to list of all moves
    """

    def get_castle_moves(self, row, cols, moves):
        if self.inCheck:
            return  # can't castle when king is in check
        if (self.whiteToMove and self.currentCastleRights.wks) or (
                not self.whiteToMove and self.currentCastleRights.bks):
            self.get_king_side_castle_moves(row, cols, moves)
        if (self.whiteToMove and self.currentCastleRights.wqs) or (
                not self.whiteToMove and self.currentCastleRights.bqs):
            self.get_queen_side_castle_moves(row, cols, moves)

    def get_king_side_castle_moves(self, row, cols, moves):
        if self.board[row][cols + 1] == '--' and self.board[row][cols + 2] == '--':
            if not self.square_under_attack(row, cols + 1) and not self.square_under_attack(row, cols + 2):
                moves.append(Move((row, cols), (row, cols + 2), self.board, is_castle_move=True))

    def get_queen_side_castle_moves(self, row, cols, moves):
        if self.board[row][cols - 1] == '--' and self.board[row][cols - 2] == '--' and self.board[row][
            cols - 3] == "--" and \
                not self.square_under_attack(row, cols - 1) and not self.square_under_attack(row, cols - 2):
            moves.append(Move((row, cols), (row, cols - 2), self.board, is_castle_move=True))


class CastleRights:
    def __init__(self, wks, bks, wqs, bqs):
        self.wks = wks
        self.bks = bks
        self.wqs = wqs
        self.bqs = bqs


class Move:
    # maps keys to values
    # key : value

    ranks_to_rows = {"1": 7, "2": 6, "3": 5, "4": 4,
                     "5": 3, "6": 2, "7": 1, "8": 0}
    rows_to_ranks = {v: k for k, v in ranks_to_rows.items()}
    files_to_cols = {"a": 0, "b": 1, "c": 2, "d": 3,
                     "e": 4, "f": 5, "g": 6, "h": 7}
    cols_to_files = {v: k for k, v in files_to_cols.items()}
    
    
    
    def __init__(
        self,
        start_sq,
        end_sq,
        board,
        is_en_passant_move=False,
        is_castle_move=False,
        promotion_choice="Q",
    ):
        self.start_row = start_sq[0]
        self.start_cols = start_sq[1]
        self.end_row = end_sq[0]
        self.end_cols = end_sq[1]

        self.piece_moved = board[self.start_row][self.start_cols]
        self.piece_captured = board[self.end_row][self.end_cols]

        self.is_pawn_promotion = (
            (self.piece_moved == "wp" and self.end_row == 0)
            or
            (self.piece_moved == "bp" and self.end_row == 7)
        )

        if self.is_pawn_promotion:
            if promotion_choice not in ("Q", "R", "B", "N"):
                raise ValueError("Invalid promotion piece.")

            self.promotion_choice = promotion_choice
        else:
            self.promotion_choice = None

        self.is_en_passant_move = is_en_passant_move

        if is_en_passant_move:
            self.piece_captured = (
                "wp" if self.piece_moved == "bp" else "bp"
            )

        self.is_castle_move = is_castle_move
        self.is_piece_capture = self.piece_captured != "--"

        self.move_id = (
            self.start_row * 1000
            + self.start_cols * 100
            + self.end_row * 10
            + self.end_cols
        )



    def __eq__(self, other):
        if isinstance(other, Move):
            return (
                self.move_id == other.move_id
                and self.promotion_choice == other.promotion_choice
            )
        return False

    def get_chess_notation(self):
        # you can add this to make real chess notation
        return self.get_rank_files(self.start_row, self.start_cols) + "-->" + \
            self.get_rank_files(self.end_row, self.end_cols)

    def get_rank_files(self, row, cols):
        return self.cols_to_files[cols] + self.rows_to_ranks[row]

    def __str__(self):
        # castle move
        if self.is_castle_move:
            return "O-O" if self.end_cols == 6 else "O-O-O"

        end_square = self.get_rank_files(self.end_row, self.end_cols)
        # pawn moves
        if self.piece_moved[1] == "p":
            if self.is_piece_capture:
                notation = self.cols_to_files[self.start_cols] + "x" + end_square
            else:
                notation = end_square

            if self.is_pawn_promotion:
                notation += "=" + self.promotion_choice

            return notation

            # pawn promotion

        # two of the same type of piece moving to a square , Nbd2 if both knights can move to d2

        # also adding + for check move, and # for checkmate move

        # piece moved
        move_string = self.piece_moved[1]
        if self.is_piece_capture:
            move_string += "x"
        return move_string + end_square

    def __hash__(self):
        return hash((self.move_id, self.promotion_choice))
