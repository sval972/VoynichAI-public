from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1]

def verify():
 from tools.E844_io import read
 inv=read('results/operations/packaging263_tooling_identity_20261019/inventory.json')
 for f in inv['files']:
  if hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()!=f['SHA256']:raise ValueError('recorded parser tooling changed')
 return inv

def parser():
 inv=verify();cache=R/'cache/E864/pycache';cache.mkdir(parents=True,exist_ok=True);sys.pycache_prefix=str(cache);sys.dont_write_bytecode=True
 if inv['site']not in sys.path:sys.path.insert(0,inv['site'])
 import packaging
 from packaging.utils import parse_wheel_filename
 if packaging.__version__!='26.3' or Path(packaging.__file__).resolve().parent!=Path(inv['package_root']).resolve():raise ValueError('parser version/origin')
 return parse_wheel_filename
