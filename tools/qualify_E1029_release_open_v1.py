from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1029_io as io
from tools.E1029_lifecycle import render,exact_return,runtime
from tools.E1029_source_view import exact_return as source_return
from tools.E1029_assessment_A import assess as A,NAMES
from tools.E1029_assessment_B import assess as B
def main():
 q=io.read('data/metadata/E1029_qualification.json');assert q['status']=='PASS'
 for p,h in q['bindings'].items():assert io.sha(p)==h
 checks=[]
 for variant in ['positive','error','overcap','badindex']:
  a=io.read(io.BASE+'/qualification/v1/'+variant+'/audit.json');raw=render(a);assert exact_return(dict(exit_code=0,output=raw.decode()),raw)
  for bad in [dict(exit_code=1,output=raw.decode()),dict(exit_code=True,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=0,output=raw.decode()+' '),{}]:
   try:exact_return(bad,raw);raise RuntimeError('bad aggregate accepted')
   except ValueError:pass
  checks.append(variant+'_whole_aggregate')
 for raw in ['owned whole\n'.encode(), 'é𐐀\n'.encode(),b'x'*16384]:
  assert source_return(dict(exit_code=0,output=raw.decode()),raw)
  for bad in [dict(exit_code=True,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=0,output=raw.decode()+' '),{}]:
   try:source_return(bad,raw);raise RuntimeError('bad source return accepted')
   except ValueError:pass
 checks.append('complete_source_UTF8_original_return')
 p=io.read(io.BASE+'/qualification/v1/positive/audit.json')['projection'];p=copy.deepcopy(p);p['window']=' '.join(['owned']*30)
 a=dict(documentary_window_available=True,availability_reason='OWNED quote control',support={n:True for n in NAMES},evidence={n:dict(start=0,end=len(p['window']),paraphrase='Owned') for n in NAMES})
 for fn in [A,B]:
  try:fn(p,a);raise RuntimeError('quote budget accepted')
  except ValueError:pass
 a['documentary_window_available']=False
 for fn in [A,B]:
  try:fn(None,a);raise RuntimeError('unavailable support accepted')
  except ValueError:pass
 checks.append('quote_budget_unavailable_refusal')
 code=io.local('data/metadata/E1029_capture_code.js.txt').read_text();assert code.count('tools.web__run(args)')==1 and 'verify_E1029_capture_ready_OP.py' in code and 'E1029_original_capture' in code and "open:[{ref_id:'https://fki.tic.heia-fr.ch/databases/iam-on-line-handwriting-database'}]" in code and 'search_query' not in code
 assert not io.local(io.BASE+'/raw').exists() and not io.local(io.BASE+'/tool_intent.json').exists() and not io.local(io.BASE+'/run').exists();checks.append('no_actual_capture_or_intent')
 r=runtime();assert len(r)>=2 and len({v['path'] for v in r})==len(r)
 paths=['tools/E1029_lifecycle.py','tools/E1029_source_view.py','tools/E1029_finish.py','tools/qualify_E1029_release_open_v1.py','tools/E1017_runtime.py','tools/E1012_runtime_v2.py','data/metadata/E1029_qualification.json','data/metadata/E1029_capture_code.js.txt'];io.write('data/metadata/E1029_release_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,runtime_files=r,no_actual_external_call=True,bindings={p:io.sha(p) for p in paths}));print('E1029 source/aggregate/semantic quote/runtime/capture release qualification PASS; no actual call/intent.')
if __name__=='__main__':main()
