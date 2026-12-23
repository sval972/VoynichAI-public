from pathlib import Path
import sys,runpy
R=Path(__file__).resolve().parents[1];sys.argv=['E1097_worker.py','MEASURED'];runpy.run_path(str(R/'tools/E1097_worker.py'),run_name='__main__')
