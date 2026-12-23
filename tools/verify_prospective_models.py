"""E127/E128 independent integer and rational replay; import has no I/O."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter,defaultdict
from fractions import Fraction
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
def counts(rows,snapshot):
 vocabulary=sorted({r['y'] for r in rows});ids={v:i+1 for i,v in enumerate(vocabulary)};unigram=Counter();cy=defaultdict(Counter);xy=defaultdict(Counter);binary=defaultdict(Counter)
 for r in rows:
  t=ids[r['y']];c=tuple(r['c']);unigram[t]+=1;cy[c][t]+=1;xy[(r['x'],c)][t]+=1;binary[(r['x']==snapshot['y_unit'],c)][t]+=1
 base=snapshot['base'];assert base['vocabulary']==vocabulary and base['alphabet_with_unknown']==len(vocabulary)+1 and base['fitting_examples']==len(rows);assert base['outcome_counts']==[unigram[i] for i in range(len(vocabulary)+1)]
 assert {(tuple(r['c']),r['n'],tuple(map(tuple,r['outcomes']))) for r in base['controls']}=={(c,sum(v.values()),tuple(sorted(v.items())))for c,v in cy.items()}
 assert {(r['x'],tuple(r['c']),r['n'],tuple(map(tuple,r['outcomes']))) for r in base['edges']}=={(x,c,sum(v.values()),tuple(sorted(v.items())))for (x,c),v in xy.items()}
 assert {(r['b'],tuple(r['c']),r['n'],tuple(map(tuple,r['outcomes']))) for r in snapshot['binary_cells']}=={(b,c,sum(v.values()),tuple(sorted(v.items())))for (b,c),v in binary.items()}
 assert snapshot['q_target_id']==ids.get(snapshot['q_unit'])
 return dict(vocabulary=vocabulary,ids=ids,A=len(vocabulary)+1,n=len(rows),unigram=unigram,cy=cy,xy=xy,binary=binary,y_unit=snapshot['y_unit'],q_unit=snapshot['q_unit'])
def rational(s,t,c,x):
 c=tuple(c);u=Fraction(2*s['unigram'][t]+1,2*s['n']+s['A']);cell=s['cy'].get(c,{});ctx=(cell.get(t,0)+20*u)/(sum(cell.values())+20);edgecell=s['xy'].get((x,c),{});edge=(edgecell.get(t,0)+20*ctx)/(sum(edgecell.values())+20);qid=s['ids'].get(s['q_unit'])
 if qid is None:qy=ctx
 else:
  uq=Fraction(2*s['unigram'][qid]+1,2*s['n']+s['A']);pq=(cell.get(qid,0)+20*uq)/(sum(cell.values())+20);binary=s['binary'].get((x==s['y_unit'],c),{});rq=(binary.get(qid,0)+20*pq)/(sum(binary.values())+20);qy=rq if t==qid else (1-rq)*ctx/(1-pq)
 return dict(CTX=ctx,QY=qy,EDGE=edge)
def verify():
 OUT=Path('results/E127/v1');reg=load('data/metadata/E127_preregistration.json');lock=load(OUT/'evaluation_lock.json');assert sha(reg['protocol'])==reg['sha256'];assert sha(lock['registration'])==lock['registration_sha256']
 for p,h in {**lock['input_hashes'],**lock['code_hashes']}.items():assert sha(p)==h
 assert reg['frozen_utc']<load(OUT/'started.json')['created_utc']<=lock['created_utc'];assert lock['allowed_validation_groups']==reg['allowed_validation_groups'] and lock['excluded_named_validation_groups']==reg['excluded_named_validation_groups'];assert len(reg['allowed_validation_groups'])==18 and len(reg['excluded_named_validation_groups'])==10
 assert not any(lock[k] for k in ['validation_text_parsed','final_test_used','Arabic_reserved_used']);roles=load('data/metadata/folio_split.json');total=normalizations=probabilities=0
 from src.statistics.qy_compression import QYModel,from_snapshot
 for config,meta in lock['models'].items():
  assert sha(meta['model'])==meta['model_sha256'] and sha(meta['training'])==meta['training_sha256'] and sha(meta['pool'])==meta['pool_sha256'];pool=readgz(meta['pool']);rows=readgz(meta['training']);snapshot=load(meta['model']);expected=[]
  for wi,w in enumerate(pool):
   assert roles[w['group_id']]['split']=='train'
   for j in range(3):
    a,b=w['units'][j],w['units'][j+1];expected.append(dict(window_index=wi,position=j,x=a[-1],y=b[0],c=[min(3,len(a)),min(3,len(b)),j]))
  assert rows==expected and len(pool)==meta['fitting_windows'] and len(rows)==meta['fitting_boundaries'];total+=len(rows);s=counts(rows,snapshot);m=QYModel(from_snapshot(snapshot['base']),snapshot['y_unit'],snapshot['q_unit']);assert m.snapshot()==snapshot
  for x,c in list(s['xy'])+[('unseen',[3,3,2])]:
   pp=[rational(s,t,c,x) for t in range(s['A'])]
   for k in ['CTX','QY','EDGE']:assert sum(p[k] for p in pp)==1
   for t,p in enumerate(pp):
    actual=m.probabilities(t,c,x)
    for k,v in p.items():assert 0<v<=1 and abs(float(v)-actual[k])<1e-12;probabilities+=1
   normalizations+=1
 test=(OUT/'tests.txt').read_text(encoding='utf-8');assert 'Ran 35 tests' in test and test.rstrip().endswith('OK');prior=prior_checks();dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),scientific_tests=35,training_boundaries_replayed=total,distributions_replayed=normalizations,rational_probabilities_checked=probabilities,allowed_validation_groups=18,excluded_named_validation_groups=10,prior_unique_hash_checks=len(prior),validation_text_parsed=False,final_test_used=False,Arabic_reserved_used=False));print(load(OUT/'validation.json'))
if __name__=='__main__':verify()

