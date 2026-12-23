from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
rows=[]
for name in ['audit_E858.py','prepare_E858_reading.py','record_E858_reading.py']:
 source='tools/'+name;dest=source.replace('E858','E860');s=(R/source).read_text(encoding='utf8').replace('E858','E860')
 if name=='audit_E858.py':
  start=s.index("if a['projection']is not None:");stop=s.index("a.update(",start);s=s[:start]+s[stop:];s=s.replace('no_AST_code_review_execution_extraction_install_model_or_native','no_package_execution_install_network_weights_model_native')
 (R/dest).open('xb').write((s.rstrip()+'\n').encode());rows.append(dict(source=source,source_sha256=sha(source),destination=dest,destination_sha256=sha(dest),changes='scope labels; final removes unrelated PyPI comparison and updates admitted boundary'))
write('data/metadata/E860_final_support_build_manifest.json',dict(utc=now(),adapters=rows,before_semantic_assets=True));print(json.dumps(dict(adapters=len(rows))))
