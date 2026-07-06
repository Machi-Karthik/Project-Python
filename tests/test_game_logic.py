"""Unit tests for the tic-tac-toe game logic. Run with: python -m pytest tests/
(or python -m unittest discover tests)."""

import unittest

import game_logic as gl


class TestWinner(unittest.TestCase):
    def test_empty_board_ongoing(self):
        self.assertEqual(gl.winner(gl.new_board()), (None, None))

    def test_row_win(self):
        board = ["X", "X", "X", "O", "O", "", "", "", ""]
        self.assertEqual(gl.winner(board), ("X", (0, 1, 2)))

    def test_column_win(self):
        board = ["O", "X", "", "O", "X", "", "O", "", "X"]
        self.assertEqual(gl.winner(board), ("O", (0, 3, 6)))

    def test_diagonal_win(self):
        board = ["X", "O", "O", "", "X", "", "", "", "X"]
        self.assertEqual(gl.winner(board), ("X", (0, 4, 8)))

    def test_draw(self):
        board = ["X", "O", "X", "X", "O", "O", "O", "X", "X"]
        self.assertEqual(gl.winner(board), ("draw", None))


class TestBestMove(unittest.TestCase):
    def test_takes_winning_move(self):
        board = ["O", "O", "", "X", "X", "", "", "", ""]
        self.assertEqual(gl.best_move(board, "O"), 2)

    def test_blocks_opponent_win(self):
        board = ["X", "X", "", "", "O", "", "", "", ""]
        self.assertEqual(gl.best_move(board, "O"), 2)

    def test_returns_none_on_full_board(self):
        board = ["X", "O", "X", "X", "O", "O", "O", "X", "X"]
        self.assertIsNone(gl.best_move(board, "O"))

    def test_hard_ai_never_loses(self):
        """Play the unbeatable AI (O) against every possible X strategy."""
        losses = []

        def play(board, x_to_move):
            result, _ = gl.winner(board)
            if result is not None:
                if result == "X":
                    losses.append(list(board))
                return
            if x_to_move:
                for move in gl.available_moves(board):
                    board[move] = "X"
                    play(board, False)
                    board[move] = ""
            else:
                move = gl.best_move(board, "O")
                board[move] = "O"
                play(board, True)
                board[move] = ""

        play(gl.new_board(), True)
        self.assertEqual(losses, [])


class TestAiMove(unittest.TestCase):
    def test_all_difficulties_return_legal_moves(self):
        board = ["X", "", "", "", "O", "", "", "", ""]
        for difficulty in ("easy", "medium", "hard"):
            for _ in range(20):
                move = gl.ai_move(board, "O", difficulty)
                self.assertIn(move, gl.available_moves(board))


if __name__ == "__main__":
    unittest.main()
