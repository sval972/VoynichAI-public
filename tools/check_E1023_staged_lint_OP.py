from pathlib import Path
import runpy,sys
R=Path(__file__).resolve().parents[1]
sys.argv=['tools/check_staged_source_lint_OP.py','E1023','v1']
runpy.run_path(str(R/sys.argv[0]),run_name='__main__')
