from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1]

def verify_all():
 from tools.E844_io import read
 reg=read('data/metadata/E868_preregistration.json')
 for key in ['producer_tooling','reference_tooling']:
  inv=read(reg[key])
  for f in inv['files']:
   if hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()!=f['SHA256']:raise ValueError('analysis tooling changed')
 for site in read(reg['candidate_inventory'])['sites']:
  for row in site['selected_records']:
   if hashlib.sha256(Path(row['source']).read_bytes()).hexdigest()!=row['source_SHA256']:raise ValueError('candidate METADATA changed')

def load(mode):
 from tools.E844_io import read
 assert mode in ['producer','reference'];reg=read('data/metadata/E868_preregistration.json');inv=read(reg[mode+'_tooling'])
 for f in inv['files']:
  if hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()!=f['SHA256']:raise ValueError('analysis tooling changed')
 sys.dont_write_bytecode=True;sys.pycache_prefix=str(R/'cache/E868/pycache');sys.path.insert(0,inv['site'])
 import packaging
 if packaging.__version__!=inv['version'] or Path(packaging.__file__).resolve().parent!=Path(inv['package_root']).resolve():raise ValueError('tooling version/origin')
 from packaging.requirements import Requirement
 from packaging.specifiers import SpecifierSet
 from packaging.version import Version
 return Requirement,SpecifierSet,Version
