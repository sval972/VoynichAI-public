from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.E735_worker_common import run_worker
run_worker('unknown',None)
