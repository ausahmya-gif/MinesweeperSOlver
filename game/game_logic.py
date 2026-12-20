"""Fungsi pembantu untuk status permainan."""
def count_revealed(visible):
    return sum(sum(1 for cell in row if cell) for row in visible)
