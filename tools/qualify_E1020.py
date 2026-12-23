from pathlib import Path
import sys,copy,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1020_io as io
from tools.E1020_driver import run
from tools.E1000_frame_A import evaluate as A
from tools.E1000_frame_B import evaluate as B
def problem(root,kind='positive'):
 io.local(root).mkdir(exist_ok=False);call=io.read(io.SPEC)['call'];value='https://tc11.cvc.uab.es/datasets/CROHME'
 if kind=='negative':value='No eligible literal.'
 if kind=='error':value=dict(isError=True,text=value)
 if kind=='overcap':value='x'*16385
 envelope=dict(index=0,call_args=call,started_utc='2026-10-22T01:00:00Z',finished_utc='2026-10-22T01:00:01Z',return_value=value,tool_raised=False)
 if kind=='badindex':envelope['index']=True
 c=dict(raw=root+'/raw.json',original=root+'/original.json',call=call);io.write(c['raw'],envelope);io.write(c['original'],value);return c,envelope
def main():
 root=io.BASE+'/qualification/process_v1';io.local(root).mkdir(exist_ok=False);checks=[]
 selector=io.read(io.BASE+'/selector_qualification_v2.json');assert selector['status']=='PASS'
 for p,h in selector['algorithm_bindings'].items():assert io.sha(p)==h
 for kind,want in [('positive',True),('negative',False),('error',None),('overcap',None),('badindex',None)]:
  c,e=problem(root+'/'+kind,kind);cp=root+'/'+kind+'/config.json';io.write(cp,c);a=run(cp,root+'/'+kind+'/run',True);io.write(root+'/'+kind+'/audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['prediction_pass'] is want and a['complete_ledgers_identical'] is True;checks.append(kind+'_whole_contract')
 for role in ['A','B']:
  for fault in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','input_mutation']:
   name=root+'/'+role+'_'+fault;c,e=problem(name);c['faults']={role:fault};cp=name+'/config.json';io.write(cp,c);a=run(cp,name+'/run',True);io.write(name+'/audit.json',a);assert a['prediction_pass'] is None and a['all_owned_children_ended'];checks.append(role+'_'+fault)
 c,e=problem(root+'/frames');raw=io.local(c['raw']).read_bytes();original=io.local(c['original']).read_bytes();call=c['call']
 variants=[('positive',raw,original),('duplicate',b'{"index":0,"index":0}',original),('nan',b'{"x":NaN}',original),('surrogate',b'{"x":"\\ud800"}',original),('invalid_utf8',b'\xff',original),('return_mismatch',raw,b'null'),('raw_overcap',b' '*(4*2**20+1),original)]
 for name,b,o in variants:
  left=A(b,o,call);right=B(b,o,call);assert left==right and (all(v is True for v in left['checks'].values()))==(name=='positive');checks.append('strict_frame_'+name)
 paths=[p.relative_to(R).as_posix() for p in (R/'tools').glob('*E1020*.py')]+['tools/E1000_frame_A.py','tools/E1000_frame_B.py'];io.write('data/metadata/E1020_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,no_actual_external_call=True,bindings={p:io.sha(p) for p in paths}));print('E1020 full framing/selection/process qualification PASS; no actual source query.')
if __name__=='__main__':main()
