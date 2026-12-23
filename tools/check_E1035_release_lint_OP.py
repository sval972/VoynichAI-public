import sys,runpy
sys.argv=['tools/check_E1035_staged_lint_OP.py','release']
runpy.run_path(sys.argv[0],run_name='__main__')
