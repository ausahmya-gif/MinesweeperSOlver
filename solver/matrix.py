"""Pembentukan matriks augmented."""
def build_augmented_matrix(equations):
    return [
        list(eq["coefficients"]) + [eq["result"]]
        for eq in equations
    ]
