from fractions import Fraction
import json
from .enums import ExportStatus
# from enums import ExportStatus
class JSONExporter:
    def __init__(self,output_path:str):
        self.output_path=output_path

    def serialize_number(self,value):
        if isinstance(value,Fraction):
            return str(value)
        if isinstance(value,float):
            rounded=round(value,4)
            return 0.0 if rounded==0 else rounded
        return value

    def save(self,solutions:dict[str,float],metadata:dict):
        solutions={k:self.serialize_number(v) for k,v in solutions.items()}
        result={
            "status":ExportStatus.SUCCESS.value,
            "system_info":metadata,
            "solution":solutions
        }
        with open(self.output_path,"w",encoding="utf-8") as f:
            json.dump(result,f,indent=4)

    def save_error(self,exc):
        result={
            "status":ExportStatus.ERROR.value,
            "error_type":type(exc).__name__,
            "message":str(exc)
        }
        with open(self.output_path,"w") as f:
            json.dump(result,f,indent=4)
