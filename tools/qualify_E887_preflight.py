from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E887_io as io
from tools.E887_preflight import targets,layout,prepare,canonical,reject_link_or_reparse
OUT=io.BASE+'/qualification_preflight';io.local(OUT).mkdir(parents=True);base=io.BASE+'/qualification/preflight';io.local(base).mkdir(parents=True);cases=[]
for label,setup in [('both_missing',None),('raw_parent_missing','out'),('out_parent_missing','raw')]:
 root=base+'/'+label;io.local(root).mkdir();out=root+'/out_parent/run';raw=root+'/raw_parent/raw'
 if setup:io.local(root+'/'+('out_parent' if setup=='out' else 'raw_parent')).mkdir()
 try:layout(out,raw)
 except ValueError:pass
 else:raise AssertionError(label)
 assert not io.local(out).exists() and not io.local(raw).exists();cases.append(label+'_refuses_before_either_scope')
 value=prepare(out,raw);assert value['layout']['parents_exist_and_ordinary'] and not io.local(out).exists() and not io.local(raw).exists();assert layout(out,raw)['destinations_absent'];cases.append(label+'_prepare_only_parents')
for label,existing in [('existing_run','out'),('existing_raw','raw')]:
 root=base+'/'+label;io.local(root+'/parent').mkdir(parents=True);out=root+'/parent/run';raw=root+'/parent/raw';io.local(out if existing=='out' else raw).mkdir()
 try:layout(out,raw)
 except ValueError:pass
 else:raise AssertionError(label)
 assert not io.local(raw if existing=='out' else out).exists();cases.append(label+'_refuses_without_other_scope')
for out,raw in [(base+'/x/run','../SYNTHETIC_OUTSIDE'),('results/E884/v1/run',base+'/x/raw'),(base+'/x/same',base+'/x/same'),(base+'/x/tree',base+'/x/tree/sub')]:
 try:targets(out,raw)
 except (ValueError,AssertionError):cases.append('wrong_namespace_or_overlap_'+str(len(cases)))
 else:raise AssertionError('namespace')
try:canonical('../SYNTHETIC_OUTSIDE')
except ValueError:cases.append('outside_canonical_refusal')
else:raise AssertionError('outside')
node=base+'/parent_file';io.local(node).open('xb').write(b'SYNTHETIC_NOT_A_DIRECTORY')
try:layout(node+'/run',base+'/both_missing/raw_parent/raw')
except (ValueError,NotADirectoryError):cases.append('file_parent_refusal')
else:raise AssertionError('fileparent')
from types import SimpleNamespace
reject_link_or_reparse(False,SimpleNamespace(st_file_attributes=0));cases.append('ordinary_attributes_accepted')
for link,attributes in [(True,0),(False,0x400),(False,0x410)]:
 try:reject_link_or_reparse(link,SimpleNamespace(st_file_attributes=attributes))
 except ValueError:cases.append('injected_link_reparse_refusal_'+str(len(cases)))
 else:raise AssertionError('reparse')
io.write(io.BASE+'/qualification_preflight.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,no_network_or_scope_creation_in_refusals=True,reparse_or_symlink_checks_present_not_OS_race_proof=True,actual_symlink_creation_not_performed=True));print(json.dumps(dict(status='PASS',cases=len(cases))))
