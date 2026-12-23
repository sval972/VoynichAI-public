"""Run only preregistered synthetic probes on exact selected external definitions."""
import sys,ast,time,math,hashlib,json
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump
from src.statistics.attack_kernel_audit import *
out=ROOT/'results/E070/v1';out.mkdir(parents=True,exist_ok=True);assert not (out/'started.json').exists();reg=load('data/metadata/E070_preregistration.json')
for p,h in reg['input_hashes'].items():assert sha(p)==h
start=time.perf_counter();dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),runner_sha256=sha('tools/run_attack_kernel_audit.py'),reference_sha256=sha('src/statistics/attack_kernel_audit.py')))
p=next(p for p in reg['input_hashes'] if p.endswith('.py'));source=(ROOT/p).read_text(encoding='utf-8');ns,nodes=extract(source)
dump(out/'extraction.json',[dict(name=n.name,start=n.lineno,end=n.end_lineno,ast_sha256=hashlib.sha256(ast.dump(n,include_attributes=False).encode()).hexdigest(),segment_sha256=hashlib.sha256(ast.get_source_segment(source,n).encode()).hexdigest()) for n in nodes])
lms=[]
for cap in (28,2):
 lm=ns['TrigramLM'](STREAM,max_alpha=cap);lms.append(dict(cap=cap,alphabet=lm.alpha,logp=lm.logp.tolist(),unigram=lm.unigram.tolist(),anchor_unknown=lm.anchor_bits('ab?cab')))
dump(out/'language_models.json',lms);lm=ns['TrigramLM'](STREAM);runs=[]
for m in (2,3,4):
 lines=[[x%m for x in row] for row in LINES];cm={i:i for i in range(m)};flat,tri=ns['class_arrays'](lines,cm,0);ft,tt=ns['class_arrays'](lines,cm,1)
 for seed in range(4):
  M,value=ns['attack'](flat,tri,m,lm,restarts=4,seed=seed);M2,v2=ns['attack'](flat,tri,m,lm,restarts=4,seed=seed);assert np.array_equal(M,M2) and value==v2
  runs.append(dict(m=m,seed=seed,mapping=M.tolist(),train_score=value,test_score=ns['heldout_bits'](ft,tt,M,lm),replay_identical=True))
dump(out/'optimization.json',runs)
cases=[('mapped',[[0,1,2,0]],0),('interior_unknown',[[0,9,1,2]],0),('unknown_ends',[[9,0,1,2,9]],0),('short_separate',[[0,1],[1,2]],0),('parity',[[0,1,2],[2,1,0]],1),('empty',[],0),('all_unmapped',[[9,9,9]],0),('no_odd_triples',[[0,1,2],[0,1]],1)];edges=[]
for name,lines,parity in cases:
 row=dict(name=name,lines=lines,parity=parity)
 try:
  f,t=ns['class_arrays'](lines,{0:0,1:1,2:2},parity);row.update(flat=f.tolist(),indices=[a.tolist() for a in t],triples=[[int(f[x]) for x in z] for z in zip(*t)],error=None)
 except Exception as e:row.update(error=type(e).__name__,message=str(e))
 edges.append(row)
dump(out/'boundary_cases.json',edges)
lines=[[x%3 for x in row] for row in LINES];cm={i:i for i in range(3)};indices=[]
for anchor in [0.0,-1000.0,'equal']:
 a=indices[0]['result']['scrambled_bits'] if anchor=='equal' else anchor;r=ns['match_index'](lines,cm,3,lm,a,restarts=4,seed=0);r['index_is_nan']=math.isnan(r['index']);r['index']=finite(r['index']);indices.append(dict(anchor=a,result=r))
dump(out/'match_indices.json',indices);dump(out/'run.json',dict(status='run_complete',created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-start,optimizer_calls=30,source_path=p,source_sha256=sha(p),numpy_version=np.__version__,native_files_used=False));print(load(out/'run.json'))
