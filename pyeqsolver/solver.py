from fractions import Fraction
from .exceptions import InconsistentSystemException,DimensionMismatchException
from .exporter import JSONExporter
from .parser import EquationParser
from .enums import SystemType, ConsistencyStatus
from .steps import Step, format_fraction,format_number

class GaussianSolver:
    def __init__(
        self,
        matrix: list[list[float | int | Fraction]],
        variables,
        precision: int = 4,
        record_steps: bool = False,
        exact=False
    ):
        self.exact = any(
            isinstance(value, Fraction)
            for row in matrix
            for value in row
        )

        if self.exact:
            self.matrix = [[Fraction(v) for v in row] for row in matrix]
        else:
            self.matrix = [list(row) for row in matrix]

        self.variables = variables
        self.precision = precision
        self.cols, self.rows = len(self.variables), len(self.matrix)
        self.free_variables = []
        self.record_steps = record_steps
        self.steps: list[Step] = []
    
    def solve(self)->dict[str,float]:
        self._forward_eliminate()
        #check the type of the system
        system_type=self._get_system_type()
        if system_type==SystemType.UNDERDETERMINED:
            raise DimensionMismatchException(f"{self.rows} equations for {len(self.variables)} ({[var for var in self.variables]})")

        #check the consistency of the matrix
        consistency=self._check_consistency()
        if consistency==ConsistencyStatus.NO_SOLUTION:
            raise InconsistentSystemException("The system has no solution")
        if consistency== ConsistencyStatus.INFINITELY_MANY_SOLUTIONS:
            raise InconsistentSystemException("Infinitely many solutions")
        solution=self._back_substitute()
        # ex=JSONExporter("output.txt")
        # ex.save( dict(zip(self.variables,solution)),self.get_metadata())
        return dict(zip(self.variables,solution))
    def get_metadata(self):
        return {"num_variables": self.cols,
                "num_equations": self.rows}

    def _record(self,description,pivot=None,target_row=None,swapped_rows=None):
        if not self.record_steps:
            return
        return self.steps.append(
            Step(matrix=tuple(tuple(row)for row in self.matrix),
            description=description,
            pivot=pivot,
            target_row=target_row,
            swapped_rows=swapped_rows
            ))

    def explain(self):
        lines=[]
        for number,step in enumerate(self.steps,start=1):
            lines.append(f"Step {number}: {step.description}")
            cells = [[format_number(v, self.precision) for v in row] for row in step.matrix]
            width = max(len(c) for row in cells for c in row)
            for row in cells:
                left = "  ".join(c.rjust(width) for c in row[:-1])
                lines.append(f"  [ {left} | {row[-1].rjust(width)} ]")
            lines.append("")
        return "\n".join(lines)
    def _partial_pivoting(self,pivot_row:int,pivot_col:int):
        max_r=pivot_row
        for i in range(pivot_row+1,self.rows):
            if abs(self.matrix[i][pivot_col])>abs(self.matrix[max_r][pivot_col]):
                max_r=i
        if max_r !=pivot_row:
            self.matrix[pivot_row],self.matrix[max_r]=self.matrix[max_r],self.matrix[pivot_row]
            self._record(
                f"Swap R{pivot_row+1} <-> R{max_r+1}",
                pivot=(pivot_row,pivot_col),
                swapped_rows=(pivot_row,max_r)
            )
        return self.matrix
    
    def _forward_eliminate(self):
        self.steps=[]
        self._record("Initial Augmented Matrix")
        if isinstance(self.variables,dict):
            self.variables=list(self.variables.keys())
        pivot_row=0
        self.pivot_cols=[]
        for pivot_col in range(self.cols):

            if pivot_row>=self.rows:
                break
            self._partial_pivoting(pivot_row,pivot_col)
            pivot=self.matrix[pivot_row][pivot_col]

            if self._is_zero(pivot):
                self.free_variables.append(self.variables[pivot_col])
                continue  
            # Normalization
            for j in range(len(self.matrix[pivot_row])):
                self.matrix[pivot_row][j]/=pivot

            if pivot!=1:
                self._record(
                    f"R{pivot_row + 1} -> {format_fraction(1/pivot, self.precision)}*R{pivot_row + 1} ",
                    pivot=(pivot_row, pivot_col),
                    target_row=pivot_row,
                )

            #Elimination
            for i in range(pivot_row+1,self.rows):
                factor=self.matrix[i][pivot_col]
                for k in range(pivot_col,len(self.matrix[i])):
                    self.matrix[i][k]-=factor*self.matrix[pivot_row][k]
                self.matrix[i][pivot_col] = Fraction(0) if self.exact else 0.0
                if not self._is_zero(factor):
                    self._record(
                        f"R{i + 1} -> R{i + 1} - ({format_number(factor, self.precision)})*R{pivot_row + 1}",
                        pivot=(pivot_row, pivot_col),
                        target_row=i,
                    )
            self.pivot_cols.append(pivot_col)
            pivot_row+=1
        self._record("Triangular (row-echelon) form") 

        return self.matrix
    
    def _back_substitute(self):
        sol=[Fraction(0) if self.exact else 0.0 for _ in range(self.cols)]
        for i in range(self.cols-1,-1,-1):
            sol[i]=self.matrix[i][-1]
            for j in range(i+1,self.cols):
                sol[i]-=sol[j]*self.matrix[i][j]
        result=[
            value if self.exact else round(self._clean_float(value),self.precision)
            for value in sol
        ]
        return result

    def _rank(self,matrix):
        rank = 0
        for row in matrix:
            if any(not self._is_zero(value)for value in row):
                rank += 1
        return rank
    
    def _is_zero(self,value:float)->bool:
        if self.exact:
            return value ==0
        return abs(value)<1e-9

    def _clean_float(self,value):
        if self._is_zero(value):
            return 0.0
        return value

    def _check_consistency(self):
        coefficient_matrix = [
            row[:-1] for row in self.matrix
        ]

        rank_a = self._rank(coefficient_matrix)
        rank_aug = self._rank(self.matrix)

        if rank_a != rank_aug:
            return ConsistencyStatus.NO_SOLUTION

        if rank_a ==len(self.variables):
            return ConsistencyStatus.UNIQUE_SOLUTION

        return ConsistencyStatus.INFINITELY_MANY_SOLUTIONS

    def _get_system_type(self):
        if self.rows==self.cols:
            return SystemType.DETERMINED
        if self.rows<self.cols:
            return SystemType.UNDERDETERMINED
        return SystemType.OVERDETERMINED

# Testing
if __name__=="__main__":

    # matrix = [
    #     [Fraction(2), Fraction(1), Fraction(1)],
    #     [Fraction(1), Fraction(2), Fraction(1)]
    # ]
    matrix=[[2,1,1],[1,2,1]]

    variables = ["x", "y"]

    solver = GaussianSolver(matrix, variables)
    print(solver.solve())
    print(solver.explain())