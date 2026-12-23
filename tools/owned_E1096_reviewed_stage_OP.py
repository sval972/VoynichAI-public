from pathlib import Path
import sys,runpy
R=Path(__file__).resolve().parents[1]
sys.argv=['E1096_context_worker.py','REVIEWED_NETWORK_HTML']
runpy.run_path(str(R/'tools/E1096_context_worker.py'),run_name='__main__')
