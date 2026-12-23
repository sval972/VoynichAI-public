from pathlib import Path
import sys,hashlib,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E512_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E512_output_binding_v1.json')['bindings']);o=Path('results/E512/v1');cases=load(o/'cases.json');rows=0;bytesread=0
for c in cases:
 lines=[]
 with Path(c['source']).open('rb') as f:
  for _ in range(24):
   b=f.readline()
   if not b:break
   lines.append(b)
 body=b''.join(lines);bytesread+=len(body);assert len(body)==c['head_bytes_read']
 if c['status']!='READY_SCHEMA_HEAD':continue
 assert body==Path(c['head_path']).read_bytes() and hashlib.sha256(body).hexdigest()==c['head_sha256'] and len(lines)==c['lines'];expected=[]
 for j,b in enumerate(lines):
  t=b.decode('utf8').rstrip('\r\n')
  if not t:obs=dict(kind='BLANK',columns=None,id_kind=None,ten_columns=None)
  elif t[0]=='#':obs=dict(kind='COMMENT',columns=None,id_kind=None,ten_columns=None)
  else:
   cols=t.count('\t')+1;id=t.partition('\t')[0];parts=id.split('-');empty=id.split('.');positive=lambda s:bool(s) and s[0] in '123456789' and all(ch in '0123456789' for ch in s)
   kind='INTEGER' if positive(id) else 'MWT_RANGE' if len(parts)==2 and all(positive(x) for x in parts) else 'EMPTY_NODE' if len(empty)==2 and all(positive(x) for x in empty) else 'UNKNOWN';obs=dict(kind='RECORD',columns=cols,id_kind=kind,ten_columns=cols==10);rows+=1
  expected.append(dict(line_ordinal=j+1,**obs))
 assert expected==c['observations'];assert sum(z['kind']=='RECORD' for z in expected)==c['record_rows']
dump(o/'independent_head_schema_audit.json',dict(status='pass',files=8,head_bytes_read=bytesread,record_rows=rows,byte_prefixes_and_all_line_classifications_checked=True,production_probe_not_imported=True,no_full_file_text_or_protected_values=True))
