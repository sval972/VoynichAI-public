from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1011_common as io
from tools.E1011_lifecycle import render,exact_return
from tools.E1011_driver import run
from tools.E1011_parser_A import parse as A
from tools.E1011_parser_B import parse as B
def main():
 old=io.read('data/metadata/E1011_qualification.json');assert old['status']=='PASS'
 for p,h in old['bindings'].items():assert io.sha(p)==h
 root=io.BASE+'/qualification/release_v2';io.local(root).mkdir(parents=True,exist_ok=False);checks=[]
 # Exact whole-file cap is a syntactically valid document with no changed caps.
 row=b'0,0,0\n';base=b'START\n'+row*4095;remaining=65536-len(base)-6
 # Increase one row by its leading coefficient zeros without exceeding64 digits:
 # distribute padding across existing rows instead of changing row count.
 rows=[row for _ in range(4096)];padding=65536-6-6-sum(map(len,rows))
 for i in range(len(rows)):
  add=min(padding,63);rows[i]=b'0'*add+rows[i];padding-=add
  if not padding:break
 assert padding==0;raw=b'START\n'+b''.join(rows)+b'BREAK\n';assert len(raw)==65536 and A(raw)==B(raw) and A(raw)['grammar'] is True;checks.append('exact65536_valid')
 scenarios=[('measured_negative',b'START\n0,0,0\n',False),('symbolic_bound',b'START\n'+b'1'*129+b',0,0\nBREAK\n',None),('ledger_cap',b'START\n'+row*4096+b'BREAK\n',None)]
 goodaudit=None
 for name,body,expected in scenarios:
  q=root+'/'+name;io.local(q).mkdir();inputs={}
  for role in ['A','B']:
   entries=[]
   for ordinal in range(8):
    p=q+'/'+role+'_'+str(ordinal)+'.bin';io.local(p).open('xb').write(body);entries.append(dict(ordinal=ordinal,slot=1,path=p,bytes=len(body),SHA256=io.sha(p)))
   inputs[role]=entries
  config=q+'/config.json';io.write(config,dict(inputs=inputs));audit=run(config,q+'/run',True);io.write(q+'/audit.json',audit);assert audit['prediction_pass'] is expected and audit['P0']=='PASS_SCOPED_PROVENANCE' and audit['all_owned_children_ended'];checks.append(name)
  if name=='measured_negative':assert audit['P1']=='MEASURED_GRAMMAR_FAILURE';goodaudit=audit
  if name=='ledger_cap':
   assert audit['P1']=='NOT_READY_INPUT_OR_OUTPUT_CONTRACT'
   for role in ['A','B']:assert io.local(q+'/run/'+role+'_ledger.jsonl').stat().st_size==4*2**20+1
 for name in ['measured_negative','symbolic_bound','ledger_cap']:
  a=io.read(root+'/'+name+'/audit.json');raw=render(a);assert exact_return(dict(exit_code=0,output=raw.decode('ascii')),raw)
  for bad in [dict(exit_code=1,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=True,output=raw.decode()),dict(exit_code=0,output=raw.decode()+' '),{}]:
   try:exact_return(bad,raw);raise AssertionError('bad original return accepted')
   except ValueError:pass
  checks.append('reading_'+name)
 a=io.read(io.BASE+'/qualification/v2/process/0/audit.json');raw=render(a);assert len(raw)<=4096;assert exact_return(dict(exit_code=0,output=raw.decode()),raw);checks.append('positive_full8_view')
 paths=['tools/E1011_lifecycle.py','tools/qualify_E1011_release_v2.py','data/metadata/E1011_qualification.json']
 io.write('data/metadata/E1011_release_qualification_v2.json',dict(utc=io.now(),status='PASS',checks=checks,actual_source_parses=0,bindings={p:io.sha(p) for p in paths}));print('E1011 release/reading/cap qualifications PASS; actual source unopened.')
if __name__=='__main__':main()
