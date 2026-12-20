"""Pembuatan papan Minesweeper. Nilai -1 menandakan ranjau."""
import random


def generate_board(rows: int, cols: int, mine_count: int, first_safe=None, rng=None):
    if rows <= 0 or cols <= 0:
        raise ValueError("Ukuran papan harus positif.")
    if not 0 <= mine_count < rows * cols:
        raise ValueError("Jumlah ranjau harus minimal 0 dan lebih kecil dari jumlah kotak.")

    rng = rng or random
    # Lindungi area 3x3 di sekitar klik pertama. Dengan demikian petak pertama
    # pasti bernilai 0 dan flood reveal membuka tetangga aman tanpa tebakan awal.
    forbidden = set()
    if first_safe is not None:
        first_row, first_col = first_safe
        if not (0 <= first_row < rows and 0 <= first_col < cols):
            raise ValueError("Koordinat klik pertama di luar papan.")
        forbidden = {
            (r, c)
            for r in range(max(0, first_row - 1), min(rows, first_row + 2))
            for c in range(max(0, first_col - 1), min(cols, first_col + 2))
        }

    candidates = [
        (r, c) for r in range(rows) for c in range(cols)
        if (r, c) not in forbidden
    ]
    if mine_count > len(candidates):
        raise ValueError(
            f"Jumlah ranjau terlalu banyak. Maksimal {len(candidates)} "
            "untuk posisi klik pertama ini."
        )

    mines = set(rng.sample(candidates, mine_count))
    board = [[0 for _ in range(cols)] for _ in range(rows)]
    for r, c in mines:
        board[r][c] = -1

    for r in range(rows):
        for c in range(cols):
            if board[r][c] != -1:
                board[r][c] = sum(
                    (nr, nc) in mines for nr, nc in neighbors(r, c, rows, cols)
                )
    return board


def neighbors(row: int, col: int, rows: int, cols: int):
    """Menghasilkan koordinat tetangga yang berada di dalam papan."""
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            nr, nc = row + dr, col + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                yield nr, nc
