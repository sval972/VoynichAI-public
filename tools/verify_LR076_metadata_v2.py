from pathlib import Path
import sys,runpy
sys.path.insert(0,str(Path.cwd()))
sys.argv=['tools/finalize_LR076_metadata_v2.py','audit']
runpy.run_path(sys.argv[0],run_name='__main__')
