from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load
from tools.E745_worker_common import run
run('known',load('results/E745/v1/reference_truth.json')['reference_visible_key'])
