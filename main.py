from pyeqsolver import EquationParser, GaussianSolver, JSONExporter
from pyeqsolver.exceptions import PyEqSolverError
import argparse
arg_parser = argparse.ArgumentParser()

# arg_parser.add_argument("--input", type=str, default="data/input_equations.txt")
arg_parser.add_argument("--input", type=str, default="tests/data/test4.txt")
arg_parser.add_argument("--output", type=str, default="data/solution.json")
arg_parser.add_argument("--exact",action="store_true")
arg_parser.add_argument("--precision",type=int,default=6)
args = arg_parser.parse_args()


exporter = JSONExporter(output_path=args.output)

try:
    # 1. Parse equations from the file
    parser = EquationParser(file_path=args.input,exact=args.exact)
    matrix, variables = parser.parse(),parser.variables

    # 2. Solve with Gaussian Elimination
    solver = GaussianSolver(matrix=matrix, variables=variables,precision=args.precision)
    solutions = solver.solve()   # {'x1': 0.0, 'x2': 1.0, 'x3': 2.0}

    # 3. Export the result
    exporter.save(solutions=solutions, metadata=solver.get_metadata())
    print("Solved. Results written to data/solution.json")

except (PyEqSolverError, FileNotFoundError) as e:
    exporter.save_error(e)
    print(f"Could not solve the system: {e}")
