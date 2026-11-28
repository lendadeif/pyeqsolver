"""Gaussian elimination that records every step.

Adapt this into your existing solver.py: the only change you need is to call
`steps.append(Step(...))` after each row operation.
"""

from fractions import Fraction

from .steps import Step, snapshot, format_number


def eliminate_with_steps(
    augmented: list[list],
) -> tuple[list[list[Fraction]], list[Step]]:
    """Forward elimination with partial pivoting.

    Returns the row-echelon matrix and the list of recorded steps.
    All arithmetic uses Fraction, so the steps are exact.
    """
    m = [[Fraction(x) for x in row] for row in augmented]
    rows = len(m)
    cols = len(m[0]) - 1  # last column is the right-hand side
    steps: list[Step] = [Step(snapshot(m), "Initial augmented matrix")]

    pivot_row = 0
    for col in range(cols):
        if pivot_row >= rows:
            break

        # Partial pivoting: pick the row with the largest absolute value.
        best = max(range(pivot_row, rows), key=lambda r: abs(m[r][col]))
        if m[best][col] == 0:
            continue  # no pivot in this column

        if best != pivot_row:
            m[pivot_row], m[best] = m[best], m[pivot_row]
            steps.append(
                Step(
                    snapshot(m),
                    f"Swap R{pivot_row + 1} <-> R{best + 1}",
                    pivot=(pivot_row, col),
                    swapped_rows=(pivot_row, best),
                )
            )

        for r in range(pivot_row + 1, rows):
            if m[r][col] == 0:
                continue
            factor = m[r][col] / m[pivot_row][col]
            m[r] = [a - factor * b for a, b in zip(m[r], m[pivot_row])]
            steps.append(
                Step(
                    snapshot(m),
                    f"R{r + 1} -> R{r + 1} - ({format_number(factor)})*R{pivot_row + 1}",
                    pivot=(pivot_row, col),
                    target_row=r,
                )
            )
        pivot_row += 1

    steps.append(Step(snapshot(m), "Triangular (row-echelon) form"))
    return m, steps


def back_substitute(echelon: list[list[Fraction]]) -> list[Fraction] | None:
    """Solve a square, unique-solution system in row-echelon form.

    Returns None if the system is not square or has no unique solution.
    """
    n = len(echelon[0]) - 1
    if len(echelon) < n:
        return None
    x = [Fraction(0)] * n
    for i in range(n - 1, -1, -1):
        if echelon[i][i] == 0:
            return None
        total = sum(echelon[i][j] * x[j] for j in range(i + 1, n))
        x[i] = (echelon[i][n] - total) / echelon[i][i]
    # Any leftover rows must read 0 = 0, otherwise the system is inconsistent.
    for row in echelon[n:]:
        if row[n] != 0:
            return None
    return x
