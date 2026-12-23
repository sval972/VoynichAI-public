from pathlib import Path
import sys,copy,itertools,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1034_io as io
from tools.E1034_driver import run
from tools.E1034_document_A import project as A
from tools.E1034_document_B import project as B
from tools.E1034_assessment_A import assess as SA,NAMES
from tools.E1034_assessment_B import assess as SB
def problem(root,value='owned traces symbols assignments',kind='normal'):
 io.local(root).mkdir(exist_ok=False);call=io.read(io.SPEC)['call'];e=dict(index=0,call_args=call,started_utc='2026-10-22T01:00:00Z',finished_utc='2026-10-22T01:00:01Z',return_value=value,tool_raised=kind=='raised')
 if kind=='badindex':e['index']=True
 c=dict(raw=root+'/raw.json',original=root+'/original.json',call=call);io.write(c['raw'],e);io.write(c['original'],value);return c,e
def main():
 root=io.BASE+'/qualification/v1';io.local(root).mkdir(exist_ok=False);checks=[];call=io.read(io.SPEC)['call'];_,base=problem(root+'/base')
 for name,value in [('string','owned'),('blocks',dict(content=[dict(type='text',text='owned'),dict(type='text',text='whole')])),('json',dict(owned='é𐐀')),('exact_ascii_cap','x'*16384),('exact_utf8_cap','é'*8192)]:
  e=dict(base,return_value=value);p=A(e,call);assert p==B(e,call) and p['window']==(value if type(value)is str else p['window']) and p['omitted_scalars']==0 and p['window_scalars']==p['full_representation_scalars'];checks.append(name)
 for name,value in [('scalar_overcap','x'*16385),('byte_overcap','é'*8193),('serialized_overcap','x'*(2**21+1))]:
  for fn in [A,B]:
   try:fn(dict(base,return_value=value),call);raise RuntimeError('whole bound accepted')
   except ValueError:pass
  checks.append(name+'_whole_refusal_no_prefix')
 for kind in ['raised','service']:
  e=dict(base,tool_raised=kind=='raised',return_value=dict(isError=True,text='private') if kind=='service' else base['return_value']);p=A(e,call);assert p==B(e,call) and p['window'] is None;checks.append(kind)
 p=A(base,call)
 for flags in itertools.product([False,True],repeat=3):
  a=dict(documentary_window_available=True,availability_reason='OWNED fixture only',support=dict(zip(NAMES,flags)),evidence={n:dict(start=0,end=5,paraphrase='Owned assertion') if f else None for n,f in zip(NAMES,flags)});assert SA(p,a)==SB(p,a) and SA(p,a)['prediction_pass']==all(flags);checks.append('conjunction_'+str(flags))
 a=dict(documentary_window_available=False,availability_reason='OWNED unavailable',support={n:None for n in NAMES},evidence={n:None for n in NAMES});assert SA(None,a)==SB(None,a) and SA(None,a)['prediction_pass'] is None
 positive=dict(documentary_window_available=True,availability_reason='OWNED fixture',support={n:True for n in NAMES},evidence={n:dict(start=0,end=5,paraphrase='Owned') for n in NAMES})
 bads=[]
 for name,mutate in [('boolflag',lambda a:a['support'].update(positional_point_channels=1)),('boolspan',lambda a:a['evidence']['positional_point_channels'].update(start=True)),('outside',lambda a:a['evidence']['positional_point_channels'].update(end=999)),('extra',lambda a:a.update(extra=1)),('missingquote',lambda a:a['evidence'].update(positional_point_channels=None))]:
  a=copy.deepcopy(positive);mutate(a)
  for fn in [SA,SB]:
   try:fn(p,a);raise RuntimeError('bad assessment accepted')
   except ValueError:pass
  checks.append(name+'_assessment_refusal')
 for name,value,kind in [('positive','owned text','normal'),('error','private error','raised'),('overcap','x'*16385,'normal'),('badindex','owned text','badindex')]:
  folder=root+'/'+name;c,e=problem(folder,value,kind);cp=folder+'/config.json';io.write(cp,c);a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['prediction_pass'] is None;checks.append(name+'_complete_process')
 for role in ['A','B']:
  for fault in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','input_mutation']:
   folder=root+'/'+role+'_'+fault;c,e=problem(folder);c['faults']={role:fault};cp=folder+'/config.json';io.write(cp,c);a=run(cp,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['P0']!='PASS_SCOPED_PROVENANCE' and a['prediction_pass'] is None and a['all_owned_children_ended'];checks.append(role+'_'+fault)
 paths=[p.relative_to(R).as_posix() for p in (R/'tools').glob('*E1034*.py')]+['tools/E1000_frame_A.py','tools/E1000_frame_B.py'];io.write('data/metadata/E1034_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,no_actual_external_call=True,bindings={p:io.sha(p) for p in paths}));print('E1034 whole-view/eight semantic conjunctions/assessment/process qualification PASS; no actual source call.')
if __name__=='__main__':main()
