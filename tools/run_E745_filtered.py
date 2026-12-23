from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.E745_worker_common import run
run('filtered')
