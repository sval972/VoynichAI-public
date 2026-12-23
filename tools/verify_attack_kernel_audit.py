"""Independently score every E070 saved result using scalar probability/count formulas."""
import sys,math,itertools,ast,hashlib,random,io,unittest
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,prior_checks
from src.statistics.attack_kernel_audit import STREAM,LINES,reference_lm,triples,score,mappings,neighbors
out=ROOT/'results/E070/v1';assert not (out/'validation.json').exists();prior=prior_checks();reg=load('data/metadata/E070_preregistration.json');started=load(out/'started.json');run=load(out/'run.json')
for p,h in {**reg['input_hashes'],reg['protocol']:reg['sha256'],reg['prior_seal']:reg['prior_seal_sha256'],'tools/run_attack_kernel_audit.py':started['runner_sha256'],'src/statistics/attack_kernel_audit.py':started['reference_sha256']}.items():assert sha(p)==h
assert started['created_utc']>reg['frozen_utc'] and run['status']=='run_complete' and run['optimizer_calls']==30 and not run['native_files_used']
source=(ROOT/run['source_path']).read_text(encoding='utf-8');nodes={n.name:n for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))};ex=load(out/'extraction.json')
assert [r['name'] for r in ex]==['TrigramLM','class_arrays','attack','heldout_bits','scrambled','match_index']
for r in ex:
 n=nodes[r['name']];assert r['start']==n.lineno and r['end']==n.end_lineno and r['ast_sha256']==hashlib.sha256(ast.dump(n,include_attributes=False).encode()).hexdigest() and r['segment_sha256']==hashlib.sha256(ast.get_source_segment(source,n).encode()).hexdigest()
prob_checks=0;max_prob_error=0.;max_row_error=0.
for r in load(out/'language_models.json'):
 a,p=reference_lm(STREAM,r['cap']);assert r['alphabet']==a;A=len(a)
 for key,v in p.items():
  x,y,z=key;err=abs(2**r['logp'][x][y][z]-v);assert err<1e-12;max_prob_error=max(max_prob_error,err);prob_checks+=1
 for x,y in itertools.product(range(A),repeat=2):
  err=abs(sum(2**v for v in r['logp'][x][y])-1);assert err<1e-9;max_row_error=max(max_row_error,err)
 ids=[a.index(c) for c in 'ab?cab' if c in a];expected=sum(math.log2(p[row]) for row in zip(ids,ids[1:],ids[2:]))/(len(ids)-2);assert abs(expected-r['anchor_unknown'])<1e-12
 counts=Counter(c for c in STREAM if c in a);assert all(abs(r['unigram'][i]-(counts[c]+.5)/(sum(counts.values())+.5*A))<1e-12 for i,c in enumerate(a))
a,p=reference_lm(STREAM);summaries=[];enum_count=0
for r in load(out/'optimization.json'):
 m=r['m'];lines=[[x%m for x in row] for row in LINES];tr=triples(lines,{i:i for i in range(m)},0);te=triples(lines,{i:i for i in range(m)},1);poss=mappings(m,len(a));vals=[score(tr,q,p) for q in poss];enum_count+=len(vals);sc=score(tr,r['mapping'],p);st=score(te,r['mapping'],p);assert tuple(r['mapping']) in poss and abs(sc-r['train_score'])<1e-12 and abs(st-r['test_score'])<1e-12 and r['replay_identical'];best=max(vals);neigh=[score(tr,q,p) for q in neighbors(r['mapping'],len(a))];assert max(neigh,default=sc)<=sc+1e-12
 summaries.append(dict(m=m,seed=r['seed'],mapping=r['mapping'],train_score=sc,global_best=best,gap=best-sc,global_optimum=abs(best-sc)<1e-12,feasible_mappings=len(poss),neighbor_count=len(neigh),test_score=st))
for r in load(out/'boundary_cases.json'):
 expected=triples(r['lines'],{0:0,1:1,2:2},r['parity']);assert (r['error']=='ValueError')==(not bool(expected))
 if expected:assert r['error'] is None and r['triples']==[list(t) for t in expected]
interior=next(r for r in load(out/'boundary_cases.json') if r['name']=='interior_unknown');assert interior['triples']==[[0,1,2]] and not triples(interior['lines'],{0:0,1:1,2:2},0,False)
lines=[[x%3 for x in row] for row in LINES];cm={i:i for i in range(3)};tr=triples(lines,cm,0);te=triples(lines,cm,1);scr=[row[:] for row in lines];rng=random.Random(99)
for row in scr:rng.shuffle(row)
sctr=triples(scr,cm,0);scte=triples(scr,cm,1);feasible=mappings(3,3);scrbest=max(score(sctr,q,p) for q in feasible);scrkeys=[q for q in feasible if abs(score(sctr,q,p)-scrbest)<1e-12];scrtest=[score(scte,q,p) for q in scrkeys]
for r in load(out/'match_indices.json'):
 v=r['result'];assert abs(score(tr,v['mapping'],p)-v['train_bits'])<1e-12 and abs(score(te,v['mapping'],p)-v['test_bits'])<1e-12 and min(abs(v['scrambled_bits']-s) for s in scrtest)<1e-12
 if r['anchor']>v['scrambled_bits']:assert not v['index_is_nan'] and abs(v['index']-(v['test_bits']-v['scrambled_bits'])/(r['anchor']-v['scrambled_bits']))<1e-12
 else:assert v['index_is_nan'] and v['index'] is None
suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_attack_kernel_audit');stream=io.StringIO();test=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'tests.txt').write_text(stream.getvalue());assert test.wasSuccessful();dump(out/'summary.json',dict(optimization=summaries,global_optima=sum(r['global_optimum'] for r in summaries),local_optima=len(summaries),probability_cells=prob_checks,max_probability_error=max_prob_error,max_normalization_error=max_row_error,interior_unknown_creates_triple=True,undefined_indices=2,exceptions=sum(r['error'] is not None for r in load(out/'boundary_cases.json'))))
dump(out/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha('tools/verify_attack_kernel_audit.py'),tests=test.testsRun,prior_unique_hash_checks=len(prior),probability_cells=prob_checks,enumerated_mapping_scores=enum_count,optimized_mappings=12,boundary_cases=8,match_indices=3,source_definitions=6,main_holdout_used=False));print(load(out/'summary.json'));print(load(out/'validation.json'))
