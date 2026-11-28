
import streamlit as st
import tempfile
import os
from pyeqsolver import EquationParser, GaussianSolver, JSONExporter
from pyeqsolver.exceptions import PyEqSolverError

# -------------------------------
# Page configuration
# -------------------------------

st.set_page_config(
    page_title="Gaussian Elimination Solver",
    page_icon="🧮",
    layout="centered"
)

st.title("🧮 Gaussian Elimination Solver")

st.write(
    "Enter a system of linear equations "
    "and solve it using Gaussian Elimination."
)

st.divider()


# -------------------------------
# Input
# -------------------------------

st.subheader("Enter your equations")

equations = st.text_area(
    "One equation per line:",
    placeholder="2x + y = 5\nx - y = 1",
    height=150
)


# -------------------------------
# Solver settings
# -------------------------------

with st.expander("Advanced Settings"):

    exact = st.checkbox("Exact arithmetic")

    precision = st.number_input(
        "Decimal precision",
        min_value=0,
        max_value=15,
        value=6
    )


# -------------------------------
# Solve
# -------------------------------

if st.button("Solve System", type="primary"):

    if not equations.strip():

        st.warning("Please enter your equations.")

    else:

        temp_path = None

        try:

            # Create temporary input file
            with tempfile.NamedTemporaryFile(
                mode="w",
                suffix=".txt",
                encoding="utf-8",
                delete=False
            ) as temp_file:

                temp_file.write(equations)
                temp_path = temp_file.name

            # Parse equations
            parser = EquationParser(
                file_path=temp_path,
                exact=exact
            )

            matrix = parser.parse()
            variables = parser.variables

            # Solve
            solver = GaussianSolver(
                matrix=matrix,
                variables=variables,
                precision=int(precision)
            )

            solutions = solver.solve()

            # Display results
            st.success("System solved successfully!")

            st.subheader("Solution")

            for variable, value in solutions.items():

                st.metric(
                    label=variable,
                    value=str(value)
                )

            # Metadata
            with st.expander("System Information"):

                st.json(solver.get_metadata())

        except (PyEqSolverError, FileNotFoundError) as e:

            st.error(f"Could not solve the system: {e}")

        except Exception as e:

            st.error(f"Unexpected error: {e}")

        finally:

            # Remove temporary file
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)
