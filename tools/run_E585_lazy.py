from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.E585_run_engine_core import run
run('LAZY')
