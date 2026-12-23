"""Repository-local exclusive physical artifacts and frozen scope checks."""
import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,x):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def check():
    reg=load('data/metadata/E1130_physical_preregistration.json')
    for p,h in reg['bindings'].items():assert sha(p)==h,p
    return reg
