"""Create distinct prospective versions without reading any actual source."""
from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E923_io as io
for name in ['producer','reference']:
 s=io.local('tools/E921_'+name+'.py').read_text(encoding='utf8').replace('from tools.E921_seed import URL,CAP','from tools.E923_io import URL,CAP')
 s=s.replace('def normalize(raw):','def normalize(raw,encoding):').replace("raw.decode('utf-8-sig','strict')","raw.decode(encoding,'strict')")
 with io.local('tools/E923_'+name+'.py').open('x',encoding='utf8',newline='\n')as f:f.write(s)
for name in ['claims','claims_reference']:
 s=io.local('tools/E921_'+name+'.py').read_text(encoding='utf8').replace('SELECTED_2019_RELEASE','SELECTED_2011_RELEASE').replace("'2019'","'2011'")
 with io.local('tools/E923_'+name+'.py').open('x',encoding='utf8',newline='\n')as f:f.write(s)
for p in io.local('tools').glob('*E923*.py'):ast.parse(p.read_text(encoding='utf8'))
io.write('data/metadata/E923_version_lineage.json',dict(utc=io.now(),old_versions_unchanged=True,new_URI_and_frozen_decoder_and_selected2011_scope=True,
 bindings={p:io.sha(p)for p in ['tools/E921_producer.py','tools/E921_reference.py','tools/E921_claims.py','tools/E921_claims_reference.py']},no_source_body_or_network=True))
print('E923 distinct collector/claim versions created prospectively, old versions preserved.')
