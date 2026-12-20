"""Enumerasi nilai variabel bebas dan klasifikasi solusi biner."""
from fractions import Fraction
from itertools import product


def classify_binary_solutions(rref, pivot_columns, variable_count, max_free=20):
    if not rref:
        # Tanpa persamaan, semua variabel tidak dapat ditentukan.
        return {"status": "underdetermined", "solutions": [], "classes": {}}

    # Gauss-Jordan menyusun baris pivot secara berurutan di bagian atas RREF.
    # Pemetaan langsung ini menghindari salah mengaitkan pivot dengan baris.
    pivot_to_row = {pivot_col: row_index
                    for row_index, pivot_col in enumerate(pivot_columns)}

    free_columns = [c for c in range(variable_count) if c not in pivot_columns]
    if len(free_columns) > max_free:
        return {
            "status": "too_many_free_variables",
            "solutions": [],
            "classes": {},
            "free_count": len(free_columns)
        }

    solutions = []
    for bits in product((0, 1), repeat=len(free_columns)):
        values = [None] * variable_count
        for col, bit in zip(free_columns, bits):
            values[col] = Fraction(bit)

        # RREF: x_p + jumlah(a_j*x_j) = b
        for pivot_col, row_index in pivot_to_row.items():
            row = rref[row_index]
            value = row[-1]
            for free_col in free_columns:
                value -= row[free_col] * values[free_col]
            values[pivot_col] = value

        if all(v in (Fraction(0), Fraction(1)) for v in values):
            solutions.append(tuple(int(v) for v in values))

    if not solutions:
        return {"status": "no_binary_solution", "solutions": [], "classes": {}}

    classes = {}
    for col in range(variable_count):
        observed = {solution[col] for solution in solutions}
        classes[col] = "safe" if observed == {0} else (
            "mine" if observed == {1} else "unknown"
        )

    status = "unique" if len(solutions) == 1 else "multiple"
    return {"status": status, "solutions": solutions, "classes": classes}
