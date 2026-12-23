from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1014_io as io
from tools.E1014_query_A import query
from tools.E1014_owned_fixtures import ROOT
from tools.E1014_lifecycle import render,exact_return,runtime
def main():
 q=io.read('data/metadata/E1014_qualification.json');assert q['status']=='PASS'
 for p,h in q['bindings'].items():assert io.sha(p)==h
 root=io.BASE+'/qualification/release_v1';io.local(root).mkdir(exist_ok=False);checks=[];base=io.read(io.BASE+'/qualification/v1/process/0/audit.json')
 for name in ['one','zero','multiple','over20']:
  d=dict(path=io.BASE+'/qualification/v1/'+name+'/nodes.jsonl.gz',receipt=io.BASE+'/qualification/v1/'+name+'/receipt.json');d.update(path_SHA256=io.sha(d['path']),receipt_SHA256=io.sha(d['receipt']));p,_=query(d,ROOT);a=copy.deepcopy(base);a.update(projection=p,prediction_pass=p['primary']);raw=render(a);assert exact_return(dict(exit_code=0,output=raw.decode('ascii')),raw);io.local(root+'/'+name+'.txt').open('xb').write(raw)
  for bad in [dict(exit_code=1,output=raw.decode()),dict(exit_code=True,output=raw.decode()),dict(exit_code=0,output=raw.decode()[:-1]),dict(exit_code=0,output=raw.decode()+' '),{}]:
   try:exact_return(bad,raw);raise RuntimeError('bad original return accepted')
   except ValueError:pass
  checks.append('original_return_'+name)
 for name in ['exact20']:
  d=dict(path=io.BASE+'/qualification/v1/'+name+'/nodes.jsonl.gz',receipt=io.BASE+'/qualification/v1/'+name+'/receipt.json');d.update(path_SHA256=io.sha(d['path']),receipt_SHA256=io.sha(d['receipt']));p,_=query(d,ROOT);a=copy.deepcopy(base);a.update(projection=p,prediction_pass=p['primary'])
  try:render(a);raise RuntimeError('oversize matching view accepted')
  except ValueError:pass
  checks.append('whole_matching_view_refused_without_subset')
 r=runtime();assert len(r)==2 and all(len(e['sha256'])==64 for e in r);paths=['tools/E1014_lifecycle.py','tools/E1013_lifecycle.py','tools/qualify_E1014_release.py','data/metadata/E1014_qualification.json']
 io.write('data/metadata/E1014_release_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,runtime_files=r,actual_candidate_queries=0,bindings={p:io.sha(p) for p in paths}));print('E1014 reading/runtime qualification PASS; no actual new metadata names queried.')
if __name__=='__main__':main()
