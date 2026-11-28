# PyEqSolver

A Python command-line solver for systems of linear equations, built on **Gaussian Elimination**.

PyEqSolver reads equations from a text file, converts them into an augmented matrix, applies forward elimination and back substitution, classifies the system, and exports the result to a JSON file.

## Features

- **Equation parsing:** reads linear equations from a plain text file, one per line.
- **Gaussian elimination:** forward elimination followed by back substitution.
- **System classification:** reports whether a system has a unique solution, no solution, or infinitely many solutions.
- **Exact fraction mode:** optional rational arithmetic (`11/5`) instead of decimals (`2.2`).
- **Configurable precision:** choose the number of decimal places in results.
- **Custom exceptions:** clear errors for invalid syntax, inconsistent systems, and dimension mismatches.
- **JSON export:** saves the solution and system metadata in a structured file.
- **CLI interface:** arguments for input path, output path, exact mode, and precision.

## Project Structure

```text
PyEqSolver/
├── main.py                  # CLI entry point
├── pyeqsolver/
│   ├── __init__.py
│   ├── parser.py            # Text -> coefficient matrix
│   ├── solver.py            # Gaussian elimination and classification
│   ├── exporter.py          # JSON output
│   └── exceptions.py        # Custom exception classes
├── data/
│   ├── input_equations.txt  # Default input
│   └── solution.json        # Default output
└── tests/                   # Unit tests (unittest)
```

## Requirements

- Python 3.11+
- No external dependencies (standard library only).

## Installation

```bash
git clone https://github.com/<your-username>/PyEqSolver.git
cd PyEqSolver
```

## Input Format

Write one equation per line in a text file, for example `data/input_equations.txt`:

```text
2x + 3y = 8
x - y = 1
```

<!-- TODO: document exactly what the parser accepts, e.g. decimal coefficients (2.5x),
     implicit coefficients (-y), variables on both sides, multi-letter variables (x1),
     spacing rules. Remove this comment once filled in. -->

## Usage

Run from the project root.

### Basic usage

```bash
python main.py
```

Reads `data/input_equations.txt` and writes `data/solution.json`.

### Custom input and output files

```bash
python main.py --input data/input_equations.txt --output data/solution.json
```

### Exact fraction mode

```bash
python main.py --exact
```

For the system above, `solution.json` contains:

```json
{
    "status": "SUCCESS",
    "solution": {
        "x": "11/5",
        "y": "6/5"
    }
}
```

### Decimal precision

Default mode returns decimals (`x = 2.2`, `y = 1.2`). Use `--precision` to control how many decimal places are kept. This is most visible with repeating decimals. Given:

```text
3x + 3y = 1
x - y = 0
```

```bash
python main.py --precision 4
```

```json
{
    "status": "SUCCESS",
    "solution": {
        "x": 0.1667,
        "y": 0.1667
    }
}
```

With `--exact`, the same system gives `"x": "1/6"` and `"y": "1/6"`.

### Help

```bash
python main.py --help
```

## CLI Arguments

| Argument        | Description                                | Default                      |
| --------------- | ------------------------------------------ | ---------------------------- |
| `--input`     | Path to the input equations file           | `data/input_equations.txt` |
| `--output`    | Path to the output JSON file               | `data/solution.json`       |
| `--exact`     | Return exact fractions instead of decimals | `False`                    |
| `--precision` | Number of decimal places                   | `6`                        |

## Example: 3×3 System

Input:

```text
x + y + z = 6
2y + 5z = -4
2x + 5y - z = 27
```

Run:

```bash
python main.py
```

Solution:

$$
x = 5, \qquad y = 3, \qquad z = -2
$$

## System Types

The `status` field in the JSON output describes the result.

| Case                      | Meaning                                                     |
| ------------------------- | ----------------------------------------------------------- |
| Unique solution           | Exactly one solution; values are listed under `solution`. |
| Inconsistent              | No solution exists.                                         |
| Infinitely many solutions | The system is underdetermined.                              |

<!-- TODO: replace this table with the exact status strings your code returns and a short
     JSON example for each case, and state whether infinite-solution systems are fully
     solved or reported only as a classification. -->

## Error Handling

Custom exceptions in `pyeqsolver/exceptions.py` cover:

- Invalid equation syntax.
- Inconsistent systems (no solution).
- Underdetermined systems (infinitely many solutions).
- Invalid input dimensions (e.g. more unknowns than equations).

<!-- TODO: list the actual exception class names and what triggers each. -->

## Running Tests

```bash
python -m unittest discover -s tests -v
```

## Built With

- Python (standard library only)
- `argparse` for CLI parsing
- `json` for result export
- `fractions` for exact rational arithmetic
- `unittest` for automated testing


<!-- Choose a license (e.g. MIT) and add a LICENSE file. -->
