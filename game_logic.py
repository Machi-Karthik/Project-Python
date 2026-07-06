"""Pure game logic for Tic Tac Toe — no UI dependencies.

The board is a list of 9 cells indexed 0..8:

    0 | 1 | 2
    ---------
    3 | 4 | 5
    ---------
    6 | 7 | 8

Each cell holds "X", "O", or "" (empty).
"""

import random

WIN_LINES = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # columns
    (0, 4, 8), (2, 4, 6),             # diagonals
)


def new_board():
    return [""] * 9


def winner(board):
    """Return ("X"|"O", winning_line) if someone won, ("draw", None) on a
    full board with no winner, or (None, None) if the game is ongoing."""
    for line in WIN_LINES:
        a, b, c = line
        if board[a] and board[a] == board[b] == board[c]:
            return board[a], line
    if all(board):
        return "draw", None
    return None, None


def available_moves(board):
    return [i for i, cell in enumerate(board) if not cell]


def _minimax(board, player, ai, alpha, beta):
    """Return (score, move) for `player` to move. Scores are from the AI's
    perspective; shorter wins score higher via the depth penalty."""
    result, _ = winner(board)
    if result == ai:
        return 10 - (9 - len(available_moves(board))), None
    if result == "draw":
        return 0, None
    if result is not None:  # opponent won
        return -10 + (9 - len(available_moves(board))), None

    opponent = "O" if player == "X" else "X"
    best_move = None
    maximizing = player == ai
    best_score = -100 if maximizing else 100
    for move in available_moves(board):
        board[move] = player
        score, _ = _minimax(board, opponent, ai, alpha, beta)
        board[move] = ""
        if maximizing:
            if score > best_score:
                best_score, best_move = score, move
            alpha = max(alpha, best_score)
        else:
            if score < best_score:
                best_score, best_move = score, move
            beta = min(beta, best_score)
        if beta <= alpha:
            break
    return best_score, best_move


def best_move(board, ai_mark):
    """Optimal move for `ai_mark` using minimax with alpha-beta pruning."""
    moves = available_moves(board)
    if not moves:
        return None
    if len(moves) == 9:  # opening: center or corner, no search needed
        return random.choice([0, 2, 4, 6, 8])
    _, move = _minimax(board, ai_mark, ai_mark, -100, 100)
    return move


def random_move(board):
    moves = available_moves(board)
    return random.choice(moves) if moves else None


def ai_move(board, ai_mark, difficulty):
    """Pick a move for the AI.

    difficulty: "easy" plays randomly, "medium" mixes random and optimal
    play, "hard" is unbeatable.
    """
    if difficulty == "easy":
        return random_move(board)
    if difficulty == "medium":
        if random.random() < 0.5:
            return random_move(board)
        return best_move(board, ai_mark)
    return best_move(board, ai_mark)
