"""Menghubungkan analisis papan, persamaan, matriks, dan solver."""
from .analyzer import analyze_board
from .equation import format_equation
from .matrix import build_augmented_matrix
from .gauss_jordan import gauss_jordan
from .classifier import classify_binary_solutions


def solve_snapshot(snapshot):
    variables, equations = analyze_board(snapshot)
    matrix = build_augmented_matrix(equations)
    names = [f"x{i+1}" for i in range(len(variables))]
    pretty_equations = [
        format_equation(eq["coefficients"], eq["result"], names)
        for eq in equations
    ]

    if not variables:
        return {
            "variables": [], "equations": [], "matrix": [],
            "rref": [], "operations": [], "status": "no_frontier",
            "classes": {}, "solutions": []
        }

    rref, pivots, operations, inconsistent = gauss_jordan(
        matrix, len(variables)
    )
    if inconsistent:
        result = {"status": "inconsistent", "solutions": [], "classes": {}}
    else:
        result = classify_binary_solutions(rref, pivots, len(variables))

    return {
        "variables": variables,
        "equations": pretty_equations,
        "matrix": matrix,
        "rref": rref,
        "operations": operations,
        **result
    }
