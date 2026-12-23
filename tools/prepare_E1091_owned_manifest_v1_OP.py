"""First prospective owned code edition, preserved even if later corrections needed."""
from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1091_io as io
assert io.parent.verify();paths={io.REG,io.SPEC,io.parent.FREEZE,'experiments/E1091_BOUNDED_FONT_RESOURCE_GRAPH_PROTOCOL.md','experiments/E1089_PROSPECTIVE_FONT_GRAPH_GATE_AMENDMENT_v1.md','data/metadata/E1091_source_history.json','data/metadata/E1091_prior_source_review.json','results/E1090/v1/generator.json','data/metadata/E1088_owned_fixtures.json','tools/E1089_font_A.py','tools/E1089_font_B.py'}
paths.update(p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1091*')if p.is_file()and p.suffix=='.py');paths.update(v['path']for v in io.read('results/E1090/v1/generator.json')['records'].values());paths.update(v['path']for k,v in io.read('data/metadata/E1088_owned_fixtures.json')['fixtures'].items()if k in ['encrypted','corrupt','missingEOF'])
for path in paths:
    if path.endswith('.py'):ast.parse((R/path).read_text())
io.write('data/metadata/E1091_owned_code_manifest_v1.json',dict(utc=io.now(),bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=io.read(io.parent.FREEZE)['runtime_files'],source_document_APIs=0));print('E1091 first explicit owned code manifest prepared; no fixture generation or graph/source callback.')
