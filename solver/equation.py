"""Format persamaan agar mudah dibaca."""
def format_equation(coefficients, rhs, variable_names=None):
    terms = []
    for i, coefficient in enumerate(coefficients):
        if coefficient:
            name = variable_names[i] if variable_names else f"x{i+1}"
            terms.append(name if coefficient == 1 else f"{coefficient}{name}")
    return (" + ".join(terms) if terms else "0") + f" = {rhs}"
