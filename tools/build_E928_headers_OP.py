from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E928_io as io
assert io.read(io.REG)['before_implementation_or_request']and io.read(io.REG)['URL']==io.URL
for old,new in [('E923_headers.py','E928_headers.py'),('E923_headers_reference.py','E928_headers_reference.py')]:
 s=io.local('tools/'+old).read_text(encoding='utf8').replace('E923','E928').replace('text/html','application/json')
 s=s.replace("{None:'utf-8-sig','utf-8':'utf-8-sig','us-ascii':'ascii','iso-8859-1':'iso8859-1','windows-1252':'cp1252'}","{None:'utf-8','utf-8':'utf-8'}")
 s=s.replace("[(None,'utf-8-sig'),('utf-8','utf-8-sig'),('us-ascii','ascii'),('iso-8859-1','iso8859-1'),('windows-1252','cp1252')]","[(None,'utf-8'),('utf-8','utf-8')]")
 s=s.replace("if 'transfer-encoding'in d:raise ValueError('transfer encoding')","if 'transfer-encoding'in d and d['transfer-encoding'][0].strip(' \\t').casefold()!='chunked':raise ValueError('transfer encoding')")
 s=s.replace("if selected['transfer-encoding']:return no","if selected['transfer-encoding']and selected['transfer-encoding'][0].strip(' \\t').lower()!='chunked':return no")
 s=s.replace(".strip().casefold()!='identity'",".strip(' \\t').casefold()!='identity'").replace(".strip().lower()!='identity'",".strip(' \\t').lower()!='identity'")
 if old=='E923_headers.py':s=s.replace("  return dict(eligible=True", "  if 'transfer-encoding'in d and length is not None:raise ValueError('ambiguous framing')\n  return dict(eligible=True")
 else:s=s.replace("  return dict(eligible=True", "  if selected['transfer-encoding']and length is not None:return no\n  return dict(eligible=True")
 ast.parse(s)
 with io.local('tools/'+new).open('xb')as f:f.write(s.encode('utf8'))
io.write('data/metadata/E928_header_version_lineage.json',dict(utc=io.now(),old_versions_preserved=True,new_JSON_UTF8_512KiB_and_unambiguous_chunked_entity_contract=True,old_bindings={p:io.sha(p)for p in ['tools/E923_headers.py','tools/E923_headers_reference.py']},no_source_request=True))
print('E928 independent prospective JSON/UTF8/framing header versions created, no request.')
