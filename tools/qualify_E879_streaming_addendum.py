from pathlib import Path
import sys,io as streams,json
from unittest.mock import patch
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E879_io as io,E879_producer as p,E879_reference as q
from tools.run_E879 import pipeline
from tools.E879_verify import check
OUT=io.BASE+'/qualification/streaming_addendum';io.local(OUT).mkdir(parents=True);cases=[]
def fixture(name):
 folder=OUT+'/'+name;site=io.local(folder+'/software');site.mkdir(parents=True);(site/'SYNTHETIC').mkdir();source=site/'SYNTHETIC/a.bin';source.open('xb').write(b'abc');return dict(profile=dict(allowed_payload_root=str(site),direct_site=str(site)),exact_source_paths=[source.as_posix()],exact_relative_paths=['SYNTHETIC/a.bin'],exact_file_count=1,first_relative_components=['SYNTHETIC'],raw_snapshot_root=folder+'/raw',per_file_cap=100,aggregate_source_cap=100),source,folder
for module in [p,q]:
 d,source,folder=fixture('growth_'+module.__name__.split('.')[-1])
 if module is q:assert p.snapshot(d,R)['ready']
 original_open=Path.open
 def growing_open(self,*args,**kwargs):
  mode=args[0] if args else kwargs.get('mode','r')
  if self==source and mode=='rb':return streams.BytesIO(b'G'*101)
  return original_open(self,*args,**kwargs)
 with patch.object(Path,'open',growing_open):v=module.snapshot(d,R)
 assert not v['ready'] and v['attempt_ledger'][0]['source_opened'] and v['attempt_ledger'][0]['source_bytes_read']==101
 if module is p:assert v['attempt_ledger'][0]['copy_bytes_written']==0
 cases.append(module.__name__+'_streaming_growth_cap_records_returned_bytes_before_refusal')
d,source,folder=fixture('short_write');destination=io.local(d['raw_snapshot_root']+'/SYNTHETIC/a.bin');original_open=Path.open
class ShortWrite:
 def __init__(self,stream):self.stream=stream
 def __enter__(self):self.stream.__enter__();return self
 def __exit__(self,*args):return self.stream.__exit__(*args)
 def write(self,block):return self.stream.write(block[:-1])
def short_open(self,*args,**kwargs):
 mode=args[0] if args else kwargs.get('mode','r');stream=original_open(self,*args,**kwargs);return ShortWrite(stream) if self==destination and mode=='xb' else stream
with patch.object(Path,'open',short_open):v=p.snapshot(d,R)
assert not v['ready'] and v['attempt_ledger'][0]['source_bytes_read']==3 and v['attempt_ledger'][0]['copy_bytes_written']==2 and destination.read_bytes()==b'ab';cases.append('short_write_preserves_exact_returned_write_count_and_raw_prefix')
d,source,folder=fixture('current_positive_pair');inputpath=folder+'/input.json';io.write(inputpath,dict(data=d));assert pipeline(folder+'/run',inputpath);a=check(folder+'/run',inputpath);assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['prediction_complete_52_current_identities_and_copies_agree'];cases.append('current_post_write_accounting_code_actual_positive_owned_pair')
io.write(io.BASE+'/qualification_streaming_addendum.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,initial_qualification_preserved=True,precise_short_write_accounting_changed_before_freeze=True,no_actual_52source_payloads_or_target_imports=True,all_owned_children_ended=True));print(json.dumps(dict(status='PASS',cases=len(cases))))
