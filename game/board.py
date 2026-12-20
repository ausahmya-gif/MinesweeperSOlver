"""Model papan; informasi ranjau tersembunyi tidak diberikan kepada solver."""
from .generator import generate_board, neighbors


class Board:
    def __init__(self, rows=9, cols=9, mine_count=10):
        self.rows = rows
        self.cols = cols
        self.mine_count = mine_count
        self.reset()

    def reset(self):
        self.solution = None
        self.visible = [[False] * self.cols for _ in range(self.rows)]
        self.flags = [[False] * self.cols for _ in range(self.rows)]
        self.game_over = False
        self.won = False
        self.first_click = True
        self.revealed_mines = set()

    def _valid(self, row, col):
        return 0 <= row < self.rows and 0 <= col < self.cols

    def _ensure_generated(self, first_cell):
        # None menjadi sentinel; koordinat (0, 0) adalah koordinat valid.
        if self.solution is None:
            self.solution = generate_board(
                self.rows, self.cols, self.mine_count,
                first_safe=first_cell
            )
            self.first_click = False

    def reveal(self, row, col):
        if not self._valid(row, col) or self.game_over:
            return "ignored"
        if self.flags[row][col]:
            return "flagged"

        if self.visible[row][col]:
            return self.chord(row, col)

        self._ensure_generated((row, col))
        if self.solution[row][col] == -1:
            self.visible[row][col] = True
            self.game_over = True
            self.revealed_mines = {
                (r, c) for r in range(self.rows) for c in range(self.cols)
                if self.solution[r][c] == -1
            }
            return "mine"

        self._flood_reveal(row, col)
        return self._check_win()

    def toggle_flag(self, row, col):
        if not self._valid(row, col) or self.game_over or self.visible[row][col]:
            return False
        self.flags[row][col] = not self.flags[row][col]
        return self.flags[row][col]

    def chord(self, row, col):
        """Buka tetangga tertutup jika jumlah flag sama dengan angka petak."""
        if (not self._valid(row, col) or self.game_over or
                not self.visible[row][col] or self.solution is None):
            return "ignored"
        clue = self.solution[row][col]
        if clue <= 0:
            return "ignored"

        adjacent = list(neighbors(row, col, self.rows, self.cols))
        flag_count = sum(self.flags[r][c] for r, c in adjacent)
        if flag_count != clue:
            return "chord_mismatch"

        for r, c in adjacent:
            if not self.visible[r][c] and not self.flags[r][c]:
                # Berhenti saat salah satu petak ternyata ranjau.
                result = self.reveal(r, c)
                if result == "mine":
                    return "mine"
                if self.game_over:
                    return result
        return self._check_win()

    def _flood_reveal(self, row, col):
        stack = [(row, col)]
        while stack:
            r, c = stack.pop()
            if self.visible[r][c] or self.flags[r][c] or self.solution[r][c] == -1:
                continue
            self.visible[r][c] = True
            if self.solution[r][c] == 0:
                for nr, nc in neighbors(r, c, self.rows, self.cols):
                    if not self.visible[nr][nc] and not self.flags[nr][nc]:
                        stack.append((nr, nc))

    def _check_win(self):
        if self.solution is not None and self._all_safe_revealed():
            self.won = True
            self.game_over = True
            return "won"
        return "revealed"

    def _all_safe_revealed(self):
        return all(
            self.visible[r][c] or self.solution[r][c] == -1
            for r in range(self.rows) for c in range(self.cols)
        )

    def visible_snapshot(self):
        """Snapshot publik; None untuk petak tertutup/flag agar solver tak bocor."""
        if self.solution is None:
            return [[None] * self.cols for _ in range(self.rows)]
        return [
            [self.solution[r][c] if self.visible[r][c]
             else (-1 if self.flags[r][c] else None)
             for c in range(self.cols)]
            for r in range(self.rows)
        ]
