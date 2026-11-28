# PyEqSolver

A Python command-line solver for systems of linear equations, built on **Gaussian Elimination** with partial pivoting. It can also **explain every row operation** and **draw the whole elimination as a single image**.

PyEqSolver reads equations from a text file, builds an augmented matrix, eliminates it step by step, classifies the system, and exports the result to JSON.

![Elimination steps](docs/example_beautiful.png)

## Features

- **Equation parsing:** reads linear equations from a plain text file, one per line.
- **Gaussian elimination:** forward elimination with partial pivoting, then back substitution.
- **System classification:** detects unique, inconsistent, and infinite-solution systems, and reports each with a custom exception.
- **Exact fraction mode:** optional rational arithmetic (`11/5`) instead of decimals (`2.2`).
- **Configurable precision:** choose the number of decimal places in results.
- **Step-by-step explanation:** prints every row operation (swap, normalize, eliminate) with the matrix after each one.
- **Visualization:** renders all steps and the final result as one image, a folder of frames, or an interactive slider.
- **JSON export:** saves the solution and system metadata.

## Project Structure

```text
PyEqSolver/
├── main.py                  # CLI entry point
├── pyeqsolver/
│   ├── __init__.py
│   ├── parser.py            # Text -> coefficient matrix
│   ├── solver.py            # GaussianSolver: elimination, classification, step recording
│   ├── steps.py             # Step dataclass and number formatting
│   ├── visualizer.py        # GaussianVisualizer (matplotlib, optional)
│   ├── enums.py             # SystemType, ConsistencyStatus
│   ├── exporter.py          # JSON output
│   └── exceptions.py        # Custom exception classes
├── data/
│   ├── input_equations.txt  # Default input
│   └── solution.json        # Default output
├── docs/
│   └── example_beautiful.png
└── tests/                   # Unit tests (unittest)
```

## Requirements

- Python 3.11+
- The solver uses only the standard library.
- **Optional:** [matplotlib](https://matplotlib.org/) for the visualization features (`pip install matplotlib`). Without it, everything else still works.

## Installation

```bash
git clone https://github.com/<your-username>/PyEqSolver.git
cd PyEqSolver
pip install matplotlib   # optional, only for visualization
```

## Input Format

Write one equation per line in a text file, for example `data/input_equations.txt`:

```text
2x + 3y = 8
x - y = 1
```

<!-- TODO: document exactly what the parser accepts (decimal coefficients, implicit
     coefficients like -y, variables on both sides, multi-letter variables, spacing).
     Remove this comment once filled in. -->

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

Default mode returns decimals. Use `--precision` to choose how many places are kept. This is most visible with repeating decimals. Given:

```text
3x + 3y = 1
x - y = 0
```

```bash
python main.py --precision 4
```

gives `x = 0.1667` and `y = 0.1667`. With `--exact` the same system gives `1/6` for both.

### Explain the steps

```bash
python main.py --explain
```

Prints every row operation and the matrix after it. For the system below:

```text
x + y + z = 6
2y + 5z = -4
2x + 5y - z = 27
```

the output starts like this:

```text
Step 1: Initial augmented matrix
  [  1   1   1 |  6 ]
  [  0   2   5 | -4 ]
  [  2   5  -1 | 27 ]

Step 2: Swap R1 <-> R3
  [  2   5  -1 | 27 ]
  [  0   2   5 | -4 ]
  [  1   1   1 |  6 ]

Step 3: R1 -> R1 / 2
  ...
```

### Visualize the elimination

```bash
python main.py --save-steps steps.png      # all steps in one image
python main.py --save-frames frames/       # one image per step (+ solution.png)
python main.py --visualize                 # interactive slider window
```

The image contains:

- the original equations in the title,
- one numbered card per step, in reading order, with arrows between neighbours,
- a color-coded header for each kind of step (initial matrix, swap, normalize, eliminate, triangular form),
- highlighted pivot, pivot row, and changed row, explained in a legend,
- a **Final result** panel with the solution (fractions also show their decimal value in exact mode).

### Use it from Python

```python
from pyeqsolver.solver import GaussianSolver
from pyeqsolver.visualizer import GaussianVisualizer

matrix = [[1, 1, 1, 6],
          [0, 2, 5, -4],
          [2, 5, -1, 27]]

solver = GaussianSolver(matrix, ["x", "y", "z"], precision=4, record_steps=True)
solution = solver.solve()          # {'x': 5.0, 'y': 3.0, 'z': -2.0}

print(solver.explain())            # text walkthrough

viz = GaussianVisualizer(solver.steps, variables=solver.variables,
                         solution=solution, precision=4)
viz.save_all("steps.png", columns=3)
```

Useful visualizer options:

| Call | Result |
|---|---|
| `save_all(path, columns=3, dpi=150)` | Everything in one image |
| `save_all(path, center_last_row=False)` | Left-align an incomplete last row |
| `save_frames(folder)` | One image per step |
| `show_all()` / `show_slider()` | Interactive windows |

`solver.steps` is filled even when `solve()` raises, so you can still draw why a system has no solution.

### View available arguments

```bash
python main.py --help
```

## CLI Arguments

| Argument | Description | Default |
|---|---|---|
| `--input` | Path to the input equations file | `data/input_equations.txt` |
| `--output` | Path to the output JSON file | `data/solution.json` |
| `--exact` | Return exact fractions instead of decimals | `False` |
| `--precision` | Number of decimal places | `6` |
| `--explain` | Print every row operation as text | `False` |
| `--visualize` | Open an interactive step slider (needs matplotlib) | `False` |
| `--save-steps PATH` | Save all steps as one image (needs matplotlib) | none |
| `--save-frames DIR` | Save one image per step into `DIR` (needs matplotlib) | none |

## Example: 3×3 System

Input:

```text
x + y + z = 6
2y + 5z = -4
2x + 5y - z = 27
```

Solution:

$$
x = 5, \qquad y = 3, \qquad z = -2
$$

## Error Handling

Custom exceptions in `pyeqsolver/exceptions.py`:

| Exception | Raised when |
|---|---|
| `InconsistentSystemException` | The system has no solution, or has infinitely many solutions |
| `DimensionMismatchException` | There are fewer equations than unknowns |

Invalid equation syntax is also reported through a custom exception.

<!-- TODO: list the exception class raised for invalid syntax. -->

## How It Works

1. The parser turns each equation into a row of the augmented matrix `[A | b]`.
2. For each column, **partial pivoting** swaps in the row with the largest absolute value.
3. The pivot row is divided by the pivot, and the pivot column is cleared in the rows below.
4. The rank of `A` and of `[A | b]` decides the case: equal ranks equal to the number of unknowns give a unique solution, different ranks mean no solution, and a smaller rank means infinitely many.
5. For a unique solution, **back substitution** computes the variables.
6. With `record_steps=True`, a `Step` (matrix snapshot, description, pivot, modified row) is stored after every operation. The explanation and the visualization both read these steps, so the math exists in one place.

## Running Tests

```bash
python -m unittest discover -s tests -v
```

## Built With

- Python (standard library)
- `argparse` for CLI parsing
- `json` for result export
- `fractions` for exact rational arithmetic
- `unittest` for automated testing
- `matplotlib` (optional) for visualization

