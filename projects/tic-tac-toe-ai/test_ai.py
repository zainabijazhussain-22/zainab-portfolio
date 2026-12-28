"""Plays every possible human choice against the AI.  Run:  python test_ai.py

Written with AI help to check tictactoe_ai_pro.py. The game file itself is unchanged.
"""
from collections import Counter

from tictactoe_ai_pro import AlphaBetaStrategy, Board, MinimaxStrategy, Outcome, Player

results = Counter()
replies = {}  # position -> move, so each position is searched only once
different = 0


def play_all(board):
    global different
    for move in board.available_moves():
        after = board.clone()
        after.play(move, Player.HUMAN)
        if after.is_terminal():
            results[after.outcome()] += 1
            continue
        key = tuple(after.cells)
        if key not in replies:
            replies[key] = AlphaBetaStrategy().choose_move(after).move
            different += replies[key] != MinimaxStrategy().choose_move(after).move
        after.play(replies[key], Player.AI)
        if after.is_terminal():
            results[after.outcome()] += 1
        else:
            play_all(after)


play_all(Board())
print("AI wins:", results[Outcome.AI_WIN], " draws:", results[Outcome.DRAW], " AI losses:", results[Outcome.HUMAN_WIN])
print("Positions compared:", len(replies), " different moves:", different)
assert results[Outcome.HUMAN_WIN] == 0 and different == 0
