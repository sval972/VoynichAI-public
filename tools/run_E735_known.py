from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load
from tools.E735_worker_common import run_worker
run_worker('known',load('results/E735/v1/reference_truth.json')['reference_visible_key'])
