"""Mengambil frontier dari snapshot publik (None = tertutup)."""
from game.generator import neighbors


def analyze_board(snapshot):
    rows = len(snapshot)
    cols = len(snapshot[0]) if rows else 0
    variables = set()
    clue_constraints = []

    for r in range(rows):
        for c in range(cols):
            clue = snapshot[r][c]
            # -1 dipakai sebagai penanda flag (mine yang ditandai pemain),
            # bukan petunjuk angka yang menghasilkan persamaan.
            if clue is None or clue == -1:
                continue
            adjacent = list(neighbors(r, c, rows, cols))
            flagged_mines = sum(snapshot[nr][nc] == -1 for nr, nc in adjacent)
            hidden = sorted(
                (nr, nc) for nr, nc in adjacent if snapshot[nr][nc] is None
            )
            if hidden:
                variables.update(hidden)
                # Flag diasumsikan sebagai mine yang ditandai pemain.
                # Jika flag salah, sistem dapat terdeteksi inkonsisten.
                clue_constraints.append((hidden, int(clue) - flagged_mines))

    ordered_variables = sorted(variables)
    index = {coord: i for i, coord in enumerate(ordered_variables)}
    equations = []
    for coords, rhs in clue_constraints:
        row = [0] * len(ordered_variables)
        for coord in coords:
            row[index[coord]] = 1
        equations.append({"coefficients": row, "result": rhs, "source": coords})
    return ordered_variables, equations
