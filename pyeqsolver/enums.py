from enum import Enum


class SystemType(Enum):
    DETERMINED = "Determined"
    UNDERDETERMINED = "Underdetermined"
    OVERDETERMINED = "Overdetermined"


class ConsistencyStatus(Enum):
    NO_SOLUTION = "No Solution"
    UNIQUE_SOLUTION = "Unique Solution"
    INFINITELY_MANY_SOLUTIONS = "Infinitely many solutions"

class SolverStatus(Enum):
    SUCCESS = "Success"
    FAILED = "Failed"

class ExportStatus(Enum):
    SUCCESS = "SUCCESS"
    ERROR = "ERROR"