"""Gauss-Jordan menggunakan Fraction agar operasi pecahan eksak."""
from fractions import Fraction


def gauss_jordan(matrix, variable_count):
    a = [[Fraction(v) for v in row] for row in matrix]
    if not a:
        return a, [], [], False

    operations = []
    pivot_columns = []
    pivot_row = 0
    row_count = len(a)

    for col in range(variable_count):
        candidate = next(
            (r for r in range(pivot_row, row_count) if a[r][col] != 0),
            None
        )
        if candidate is None:
            continue

        if candidate != pivot_row:
            a[pivot_row], a[candidate] = a[candidate], a[pivot_row]
            operations.append(f"R{pivot_row+1} <-> R{candidate+1}")

        pivot = a[pivot_row][col]
        if pivot != 1:
            a[pivot_row] = [v / pivot for v in a[pivot_row]]
            operations.append(f"R{pivot_row+1} <- R{pivot_row+1} / ({pivot})")

        for r in range(row_count):
            if r == pivot_row or a[r][col] == 0:
                continue
            factor = a[r][col]
            a[r] = [a[r][j] - factor * a[pivot_row][j]
                    for j in range(variable_count + 1)]
            operations.append(
                f"R{r+1} <- R{r+1} - ({factor}) R{pivot_row+1}"
            )

        pivot_columns.append(col)
        pivot_row += 1
        if pivot_row == row_count:
            break

    inconsistent = any(
        all(row[c] == 0 for c in range(variable_count)) and row[-1] != 0
        for row in a
    )
    return a, pivot_columns, operations, inconsistent
