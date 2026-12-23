from pathlib import Path
import ast
code=Path('tools/verify_LR007_naibbe_static.py').read_text(encoding='utf-8-sig');module=ast.parse(code);node=next(n for n in module.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='checks' for t in n.targets));checks=ast.literal_eval(node.value)
import json
inv=json.loads(Path('data/metadata/LR007_source_inventory_v2.json').read_text(encoding='utf-8-sig'))
for name,anchor in checks:
 p=next(z['local_path'] for z in inv['sources'] if z['repository_path']==name);lines=Path(p).read_text(encoding='utf8').splitlines();ids=[i+1 for i,s in enumerate(lines) if anchor in s];print(name,repr(anchor),ids)
