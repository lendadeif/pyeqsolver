"""Step recording for Gaussian elimination.

The solver records a Step after every row operation. Anything that wants to
explain or draw the process (--explain, JSON export, plots) reads these steps,
so the math lives in exactly one place.
"""

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Step:
    matrix: tuple[tuple[Fraction, ...], ...]  # snapshot AFTER the operation
    description: str                          # e.g. "R2 -> R2 - (1/2)*R1"
    pivot: tuple[int, int] | None = None      # (row, col) of the pivot used
    target_row: int | None = None             # row that was modified
    swapped_rows: tuple[int, int] | None = None


def snapshot(matrix: list[list[Fraction]]) -> tuple[tuple[Fraction, ...], ...]:
    """Immutable copy of the matrix so later operations don't change old steps."""
    return tuple(tuple(row) for row in matrix)


def format_number(value,precision:int=4) -> str:
    """'11/5' or '3' (never '3/1')."""
    if isinstance(value,Fraction):
        if value.denominator==1:
            return str(value.numerator)
        return f"{value.numerator}/{value.denominator}"

    if isinstance(value,(int,float)):
        return str(value)
    text = f"{float(value):.{precision}f}".rstrip("0").rstrip(".")
    return "0" if text in ("", "-0") else text

def format_fraction(value, precision: int = 4, max_denominator: int = 1000) -> str:
    if isinstance(value, Fraction):
        return format_number(value, precision)
    frac = Fraction(value).limit_denominator(max_denominator)
    if abs(float(frac) - float(value)) < 1e-9:   
        return format_number(frac, precision)
    return format_number(value, precision)