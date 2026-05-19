import numpy as np
import copy
from config import BOARD_SIZE, WIN_LENGTH, HUMAN, AI, EMPTY

class Board:
    def __init__(self, grid=None):
        if grid is not None:
            self.grid = np.array(grid)
        else:
            self.grid = np.zeros((BOARD_SIZE, BOARD_SIZE), dtype=int)
        self.history = []

    def place(self, pos, player):
        row, col = pos
        if self.grid[row, col] != EMPTY:
            raise ValueError(f"Cell ({row}, {col}) is already occupied")
        self.grid[row, col] = player
        self.history.append((pos, player))

    def undo(self):
        if len(self.history) > 0:
            pos, player = self.history.pop()
            row, col = pos
            self.grid[row, col] = EMPTY
            return pos, player
        return None

    def get_valid_moves(self):
        placed_indices = np.where(self.grid != EMPTY)
        if len(placed_indices[0]) == 0:
            return [(BOARD_SIZE // 2, BOARD_SIZE // 2)]

        valid_moves = set()
        for r, c in zip(*placed_indices):
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE and self.grid[nr, nc] == EMPTY:
                        valid_moves.add((nr, nc))
        return list(valid_moves)

    def check_winner(self):
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if self.grid[r, c] == EMPTY:
                    continue
                
                player = self.grid[r, c]
                # Directions: horizontal, vertical, diag, anti-diag
                directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
                for dr, dc in directions:
                    count = 1
                    for i in range(1, WIN_LENGTH):
                        nr, nc = r + dr * i, c + dc * i
                        if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE and self.grid[nr, nc] == player:
                            count += 1
                        else:
                            break
                    if count == WIN_LENGTH:
                        return player
        return None

    def is_full(self):
        return not np.any(self.grid == EMPTY)

    def is_terminal(self):
        return self.check_winner() is not None or self.is_full()

    def copy(self):
        new_board = Board()
        new_board.grid = np.copy(self.grid)
        return new_board
