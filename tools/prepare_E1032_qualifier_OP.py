from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
old='tools/qualify_E1031.py';h=sha(old);s=(R/old).read_text().replace('E1031','E1032').replace('from tools.E1032_owned import packet,GOOD,Opener','from tools.E1032_owned import packet,GOOD,Opener,make_zip,archive').replace('from tools.E1032_collect_A import collect as CA\nfrom tools.E1032_collect_B import collect as CB\nfrom tools.E1032_select_A import select as SA\nfrom tools.E1032_select_B import select as SB','from tools.E1032_directory_A import measure as DA\nfrom tools.E1032_directory_B import measure as DB').replace("'text/html","'application/zip").replace('2**21','12*2**20')
a=s.index(' html_cases=');b=s.index(" for role in ['A','B']:",a)
s=s[:a]+''' # All bodies below are OWNED ZIPs, never the actual dataset.
 for variant,expected in [('positive',True),('nested',True),('missing',False),('extra',False),('duplicate',False)]:
  raw=make_zip(variant);m,t=DA(raw);assert (m,t)==DB(raw) and t['primary'] is expected;checks.append('directory_'+variant)
 import struct,zipfile
 raw=bytearray(make_zip());cd=raw.index(b'PK\\x01\\x02');struct.pack_into('<I',raw,cd+38,0o120777<<16);m,t=DA(bytes(raw));assert (m,t)==DB(bytes(raw)) and t['conditions']['file_metadata_eligible'] is False and t['primary'] is False;checks.append('directory_symlink_refuses_file_eligibility')
 raw=bytearray(make_zip());cd=raw.index(b'PK\\x01\\x02');struct.pack_into('<H',raw,cd+10,99);m,t=DA(bytes(raw));assert (m,t)==DB(bytes(raw)) and t['conditions']['file_metadata_eligible'] is False;checks.append('unsupported_compression_not_admitted')
 raw=bytearray(make_zip());offset=30+struct.unpack_from('<H',raw,26)[0]+struct.unpack_from('<H',raw,28)[0];raw[offset]^=1;m,t=DA(bytes(raw));assert (m,t)==DB(bytes(raw)) and t['primary'] is True and m['reported_member_CRCs_not_verified'];checks.append('corrupt_payload_directory_pass_is_not_integrity')
 base=make_zip();saved={name:getattr(zipfile.ZipFile,name)for name in ['open','read','testzip','extract','extractall']}
 def poison(*args,**kwargs):raise AssertionError('owned poison: member payload operation forbidden')
 try:
  for name in saved:setattr(zipfile.ZipFile,name,poison)
  assert DA(base)==DB(base)
 finally:
  for name,value in saved.items():setattr(zipfile.ZipFile,name,value)
 checks.append('member_open_read_CRC_test_and_extraction_poison_not_called')
 for f in [DA,DB]:
  try:f(archive(['owned'+str(i)for i in range(4097)]));raise RuntimeError('entry cap accepted')
  except ValueError:pass
 checks.append('entry_cap_refuses_whole_directory_no_prefix')
 for variant,c,expected in [('positive',{},True),('negative',dict(body=make_zip('extra')),False),('unavailable',dict(status=503,poison_read=True),None),('invalid_ZIP',dict(body=b'OWNED non-ZIP'),None)]:
  folder=root+'/pipeline_'+variant;io.local(folder).mkdir();source,_=packet(folder+'/raw',c);cp=folder+'/config.json';io.write(cp,dict(source=source));a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is expected and a['complete_ledgers_identical']is True;checks.append(variant+'_complete_pipeline')
'''+s[b:]
s=s.replace("root=io.BASE+'/qualification/v1';io.local(root).mkdir(parents=True,exist_ok=False);checks=[]","root=io.BASE+'/qualification/v1';io.local(root).mkdir(parents=True,exist_ok=False);checks=[]\n d=io.read(io.BASE+'/directory_qualification.json');assert d['status']=='PASS';io.guard('OP_E1032_directory_qualification_v1')\n for p,h in d['bindings'].items():assert io.sha(p)==h\n checks.append('fresh_inherited_directory_qualification_PASS')")
s=s.replace("+['tools/E1010_process_tree_v2.py']","+['tools/E1010_process_tree_v2.py','tools/E1007_zip_A.py','tools/E1007_zip_B.py',io.BASE+'/directory_qualification.json']")
s=s.replace('owned capture/partial/EOF/header/HTML/selector/full-ledger/controller/process qualification PASS; no actual GET or source HTML.','owned opaque capture/partial/EOF/header/directory/filename/full-ledger/controller/process qualification PASS; no actual bundle GET or member read.')
ast.parse(s);new='tools/qualify_E1032.py';(R/new).open('x',encoding='utf8',newline='\n').write(s)
oldrel='tools/qualify_E1031_release.py';hr=sha(oldrel);s=(R/oldrel).read_text().replace('E1031','E1032').replace('invalid_UTF8','invalid_ZIP').replace("'experiments/E1032_RESOLVED_LITERAL_CLARIFICATION_v1.md'","'experiments/E1032_UCI_OPAQUE_BUNDLE_DIRECTORY_PROTOCOL.md'");ast.parse(s);newrel='tools/qualify_E1032_release.py';(R/newrel).open('x',encoding='utf8',newline='\n').write(s)
assert sha(old)==h and sha(oldrel)==hr;write('data/metadata/E1032_qualifier_preparation.json',dict(utc=now(),old_qualifiers_unchanged={old:h,oldrel:hr},new_bindings={p:sha(p)for p in[new,newrel]},actual_bundle_requests=0,new_qualification_root=True,no_member_payload_permission=True));print('E1032 fresh owned opaque/directory/process and release qualifiers prepared; no actual bundle request.')
