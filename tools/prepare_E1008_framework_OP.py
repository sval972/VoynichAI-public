from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
old=read('data/metadata/E1007_code_freeze.json');bindings={}
for name in ['E1007_worker.py','E1007_driver.py','prepare_E1007_reading.py','record_E1007_reading.py']:
 p='tools/'+name;assert sha(p)==old['bindings'][p];bindings[p]=sha(p);t=(R/p).read_text().replace('E1007','E1008').replace('io.verify_source()','io.verify_inputs()')
 if name=='E1007_worker.py':
  t=t.replace('import sys,os,time,json','import sys,os,time,json,zlib').replace("if not owned:io.verify_inputs();assert config==io.BASE+'/actual_config.json'and set(c)=={'packets'}and c['packets']==[io.BASE+'/raw/'+str(i)+'/packet.json'for i in range(2)]","if not owned:io.verify_inputs();assert config==io.BASE+'/actual_config.json'and set(c)=={'inputs','expected_counts'}and c['inputs']==io.read(io.SPEC)['inputs']\nelse:assert all(io.local(d[k]).is_relative_to(io.local(io.BASE+'/qualification'))for d in c['inputs'].values()for k in ['path','receipt'])")
  t=t.replace("p,rows=project(c['packets'],c.get('owned_pins')if owned else None)","p,rows=project(c['inputs'][role],c['expected_counts'])").replace("p['no_member_roles_or_native_admission']=False","p['filename_metadata_only_not_writer_or_payload_truth']=False").replace('else 128*2**20','else 64*2**20').replace('OSError,EOFError):','OSError,EOFError,zlib.error):')
 if name=='E1007_driver.py':
  t=t.replace("and set(c)=={'packets'}","and set(c)=={'inputs','expected_counts'}").replace('128*2**20','64*2**20')
  t=t.replace("count=sum(s['directory']['directory_member_count']for s in candidate['archive_slots']if s['directory']is not None)","count=sum(candidate['output_row_counts'].values())")
  t=t.replace("if all(s['directory']is not None for s in candidate['archive_slots']):ledger_equal=True","ledger_equal=True")
  start=t.index(" paths=[config]+c['packets']");end=t.index(' bindings=',start)
  t=t[:start]+" paths=[config]+[d[k]for d in c['inputs'].values()for k in ['path','receipt']]+[f.relative_to(R).as_posix()for f in io.local(out).iterdir()if f.is_file()]\n"+t[end:]
  t=t.replace('complete_directory_ledgers_identical','complete_pairing_ledgers_identical')
 ast.parse(t);target='tools/'+name.replace('E1007','E1008');(R/target).open('x',encoding='utf8',newline='\n').write(t)
write('data/metadata/E1008_framework_preparation.json',dict(utc=now(),old_frozen_component_bindings=bindings,before_actual_cached_decode=True,changes=['cached corresponding input descriptors replace packet slots','input gate replaces source gate; owned paths restricted to owned fixtures','pairing row counts and64MiB output ledger cap','zlib frame errors explicitly refused'],original_sources_unchanged=True))
print('E1008 cached full-ledger process context prepared from frozen E1007 controls.')
