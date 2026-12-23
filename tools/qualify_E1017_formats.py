from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1017_io as io
from tools.E1017_owned_inputs import bind
from tools.E1017_driver import run
Q=io.BASE+'/qualification/formats_v1'
def main():
 io.local(Q).mkdir(parents=True,exist_ok=False);cases=[]
 for name,groups,mode,primary,secondary in [('full52',26,'positive',True,True),('swapped',2,'swapped',False,None),('tied',2,'tied',False,None),('bad_pixel',2,'bad_pixel',None,None),('bad_grammar',2,'bad_grammar',None,None),('unsupported_grammar',2,'unsupported_grammar',None,None),('zero_axis',2,'zero_axis',None,None)]:
  root=Q+'/'+name;c=bind(root,groups=groups,mode=mode);path=root+'/config.json';io.write(path,c);audit=run(path,root+'/run',True);io.write(root+'/audit.json',audit);assert audit['P0']=='PASS_SCOPED_PROVENANCE' and audit['prediction_pass'] is primary and audit['complete_format_ledgers_identical'] is True and audit['all_owned_children_ended'],(name,audit['P0'],audit['prediction_pass'])
  if secondary is not None:assert audit['secondary_prediction_pass'] is secondary
  if primary is not None:assert audit['complete_score_group_ledgers_identical'] is True and audit['projection']['score_cells']==groups*4
  else:
   assert audit['secondary_prediction_pass'] is None and audit['complete_score_group_ledgers_identical'] is None
   for actor in audit['actors']:
    v=io.read(actor['result']);assert 'scores' not in v['ledgers'] and 'groups' not in v['ledgers']
  if name=='full52':assert audit['projection']['positive_margins']==26 and audit['projection']['positive_recorded']==52 and audit['all_required_sample_planes_identical'] is True
  if name=='zero_axis':assert audit['projection']['all_formats_ready'] is True and audit['projection']['mapping_status']=='UNSUPPORTED'
  if name=='bad_pixel':assert audit['projection']['pixel_failed']==1 and audit['projection']['grammar_ready']==4
  if name=='bad_grammar':assert audit['projection']['grammar_failed']==1
  if name=='unsupported_grammar':assert audit['projection']['grammar_unknown']==1
  cases.append(dict(name=name,primary=primary,pass_check=True))
 paths=['tools/E1017_io.py','tools/E1017_fixed_A.py','tools/E1017_fixed_B.py','tools/E1017_worker.py','tools/E1017_audit.py','tools/E1017_driver.py','tools/E1017_owned_inputs.py','tools/qualify_E1017_formats.py','tools/E1011_parser_A.py','tools/E1011_parser_B.py','tools/E1011_common.py','tools/E1012_decode_A.py','tools/E1012_decode_B.py','tools/E1012_io.py','tools/E1012_owned_fixtures.py','tools/E991_ledger_io.py'];io.write('data/metadata/E1017_formats_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,actual_new52_interpretations=0,bindings={p:io.sha(p) for p in paths}));print('E1017 full52owned formats/score/failed-gate/zero-axis controls PASS; real52uninterpreted.')
if __name__=='__main__':main()
