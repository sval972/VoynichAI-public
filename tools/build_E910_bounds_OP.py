from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
source='tools/qualify_E909_bounds.py';f=read('data/metadata/E909_code_freeze.json');assert sha(source)==f['bindings'][source]
s=local(source).read_text(encoding='utf8').replace('E909','E910').replace('Pages: 20','Pages: 32')
ast.parse(s);target='tools/qualify_E910_bounds.py'
with local(target).open('xb')as out:out.write(s.encode('utf8'))
write('data/metadata/E910_bounds_derivation.json',dict(utc=now(),source=source,source_SHA256=sha(source),target=target,target_SHA256=sha(target),
 source_scope_and32page_fixture_changed_only=True,no_actual_book_source=True))
print('E910 source-free bounds test adapter prepared, no source render/view.')
