import sys,runpy
sys.argv=['tools/verify_E429_error_attribution.py','--qualification-only']
runpy.run_path(sys.argv[0],run_name='__main__')
