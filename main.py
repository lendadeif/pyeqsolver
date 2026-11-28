from pyeqsolver import EquationParser, GaussianSolver, JSONExporter
from pyeqsolver.exceptions import PyEqSolverError
import argparse
arg_parser = argparse.ArgumentParser()

arg_parser.add_argument("--input", type=str, default="tests/data/test4.txt")
arg_parser.add_argument("--output", type=str, default="data/solution.json")
arg_parser.add_argument("--exact",action="store_true")
arg_parser.add_argument("--precision",type=int,default=6)

arg_parser.add_argument("--explain",action="store_true")
arg_parser.add_argument("--visualize",action="store_true")
arg_parser.add_argument("--save_steps",metavar="PATH",default="data/Visualizer_frames/output.png")
arg_parser.add_argument("--save_frames",metavar="DIR",default="data/Visualizer_frames")
args = arg_parser.parse_args()


exporter = JSONExporter(output_path=args.output)
visualize=args.explain or args.visualize or args.save_steps or args.save_frames
try:
    # 1. Parse equations from the file
    parser = EquationParser(file_path=args.input,exact=args.exact)
    matrix, variables = parser.parse(),parser.variables

    # 2. Solve with Gaussian Elimination
    solver = GaussianSolver(matrix=matrix, variables=variables,precision=args.precision,record_steps=visualize)
    solutions = solver.solve()   # {'x1': 0.0, 'x2': 1.0, 'x3': 2.0}

    # 3. Export the result
    exporter.save(solutions=solutions, metadata=solver.get_metadata())
    print("Solved. Results written to data/solution.json")
    if args.explain:
        print(solver.explain())
    if args.visualize or args.save_steps or args.save_frames:
        try:
            from pyeqsolver.visualizer import GaussianVisualizer  
            viz = GaussianVisualizer(solver.steps, variables=solver.variables,solution=solutions,precision=args.precision)
            if args.save_steps:
                viz.save_all(args.save_steps)
            if args.save_frames:
                viz.save_frames(args.save_frames)
            if args.visualize:
                viz.show_all()
        except ImportError as err:
            print(err)


except (PyEqSolverError, FileNotFoundError) as e:
    exporter.save_error(e)
    print(f"Could not solve the system: {e}")

