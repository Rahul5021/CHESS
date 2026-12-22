
import json

from browser_bridge import (
    reset_game,
    get_state,
    play_move,
    play_ai_move,
    undo_move,
)


state = json.loads(reset_game())

assert len(state["legalMoves"]) == 20
assert state["whiteToMove"] is True

print("New game: PASS")


# Human plays e2-e4

state = json.loads(
    play_move(6, 4, 4, 4)
)

assert state["board"][4][4] == "wp"
assert state["board"][6][4] == "--"
assert state["whiteToMove"] is False

print("Human move: PASS")


# AI responds

result = json.loads(
    play_ai_move(1.0)
)

state = result["state"]

assert state["whiteToMove"] is True
assert len(state["moveHistory"]) == 2

print("AI move: PASS")
print("AI search:", result["search"])


# Undo AI move

state = json.loads(undo_move())

assert state["whiteToMove"] is False
assert len(state["moveHistory"]) == 1

print("Undo AI move: PASS")


# Undo human move

state = json.loads(undo_move())

assert state["whiteToMove"] is True
assert len(state["moveHistory"]) == 0
assert len(state["legalMoves"]) == 20
assert state["board"][6][4] == "wp"

print("Undo human move: PASS")


# Reject illegal move

before = json.loads(get_state())

try:
    play_move(6, 4, 3, 4)
except ValueError:
    print("Illegal move rejection: PASS")
else:
    raise AssertionError("Illegal move accepted")

assert json.loads(get_state()) == before

print("Illegal move state preservation: PASS")


print("\nALL GAMEPLAY BRIDGE TESTS PASSED")
