"""Prospective shared production-verifier manifest; no source font/render/view API."""
from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1089_io as io
assert io.prior.preserved();pins=dict(io.read('data/metadata/E1087_code_freeze.json')['bindings']);pins.update(io.read(io.REG)['bindings']);pins[io.REG]=io.sha(io.REG)
for folder,pattern in [('tools','*E1089*'),('data/metadata','E1089*'),('experiments','E1089*'),(io.BASE,'*')]:
    for p in(R/folder).rglob(pattern):
        if p.is_file()and p.suffix not in ['.pyc','.pyo']:
            rel=p.relative_to(R).as_posix();pins[rel]=io.sha(rel)
            if p.suffix=='.py':ast.parse(p.read_text())
io.write(io.OWNED_MANIFEST,dict(utc=io.now(),bindings=pins,renderer_runtime_files=io.extra_runtime(),owned_root=io.BASE+'/qualification',source_document_APIs=0,actual_context_runtime_gate_mandatory=True));print('E1089 explicit current-code/owned-input/renderer-footprint manifest ready for SAME production verifier; no source API.')
