"""E049 independent reconstruction using explicit ABA triples and transitive closure."""
import sys,itertools,unittest,io
from pathlib import Path
from collections import defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
from src.corpus.atomic_units import UnitMap
prior=prior_checks();reg=load('data/metadata/E049_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
started=load('results/E049/v1/started.json');assert started['created_utc']>reg['frozen_utc']
for p,h in started['hashes'].items():assert sha(p)==h
result=load('results/E049/v1/results.json');rows=readgz('results/E049/v1/occurrences.jsonl.gz');edges=readgz('results/E049/v1/edges.jsonl.gz');folios=load('results/E049/v1/folios.json');membership=load('results/E030/v1/memberships.json');split=load('data/metadata/folio_split.json');expected={};maps={s:UnitMap.read(ROOT/'data/raw/E008_sources'/f) for s,f in [('ZL','STA-Eva_def.bit'),('IT','STA-EvaT_def.bit')]}
for r in readgz('results/E030/v1/records.jsonl.gz'):
 s=r['view'].split('|')[0]
 if r['view']!=s+'|strict-v1' or r['locus_id'] not in membership[s+'|strict-v1|witness_matched']:continue
 assert r['split']==split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
 for i,w in enumerate(r['tokens']):
  units,spans=maps[s].encode(w);assert units==r['units'][i] and spans==r['spans'][i]
  for panel,seq in [('EVA_CODEPOINT',list(w)),('STA_CANONICAL',units)]:expected[f"{s}|{panel}|{r['locus_id']}|{i}"]=(r,i,w,seq,spans)
assert len(rows)==len(expected)==result['occurrence_rows'] and len({r['id'] for r in rows})==len(rows)
for r in rows:
 raw,i,w,seq,spans=expected[r['id']];assert r['token']==w and r['token_index']==i and r['units']==seq and r['canonical_spans']==spans
 for k in ['page','folio_group','locus_id']:assert r[k]==raw[k]
 triples=[list(t) for t in itertools.combinations(range(len(seq)),3) if seq[t[0]]==seq[t[2]]!=seq[t[1]]];assert r['aba']==(triples[0] if triples else None) and r['impossible']==bool(triples)
 assert r['runs']==[u for u,_ in itertools.groupby(seq)]
 assert r['edges']==[dict(a=seq[j],b=seq[j+1],position=j) for j in range(len(seq)-1) if seq[j]!=seq[j+1]]
edge_expected={};folio_expected=[];closure_checks=0
for key,c in result['configurations'].items():
 source,panel=key.split('|');rr=[r for r in rows if (r['source'],r['panel'])==(source,panel)];bad=[r for r in rr if r['impossible']];types={r['token'] for r in rr};badtypes={r['token'] for r in bad}
 metrics=dict(loci=len({r['locus_id'] for r in rr}),physical_groups=len({r['folio_group'] for r in rr}),tokens=len(rr),types=len(types),alphabet_size=len({u for r in rr for u in r['units']}),unit_positions=sum(len(r['units']) for r in rr),one_unit_tokens=sum(len(r['units'])==1 for r in rr),impossible_tokens=len(bad),impossible_types=len(badtypes),impossible_token_fraction=len(bad)/len(rr),impossible_type_fraction=len(badtypes)/len(types))
 assert all(c[k]==v for k,v in metrics.items())
 for f in sorted({r['folio_group'] for r in rr}):
  ff=[r for r in rr if r['folio_group']==f];folio_expected.append(dict(source=source,panel=panel,folio_group=f,tokens=len(ff),impossible_tokens=sum(r['impossible'] for r in ff)))
 for scope,g in c['graphs'].items():
  subset=[r for r in rr if scope=='ALL' or not r['impossible']];vs=sorted({u for r in subset for u in r['units']});ee=defaultdict(list)
  for r in subset:
   for e in r['edges']:ee[e['a'],e['b']].append(dict(id=r['id'],position=e['position']))
  for (a,b),support in ee.items():edge_expected[source,panel,scope,a,b]=support
  assert g['vertices']==vs and g['tokens']==len(subset) and g['edge_count']==len(ee)
  reach={(a,b):((a,b) in ee) for a in vs for b in vs}
  for k in vs:
   for a in vs:
    for b in vs:reach[a,b]=reach[a,b] or (reach[a,k] and reach[k,b]);closure_checks+=1
  components=[];unassigned=set(vs)
  while unassigned:
   a=min(unassigned);comp=sorted(b for b in unassigned if b==a or reach[a,b] and reach[b,a]);components.append(comp);unassigned.difference_update(comp)
  assert components==g['components']
  acyclic=not any(reach[u,u] for u in vs);assert g['feasible']==acyclic
  cyclic=[c for c in components if len(c)>1];assert len(g['cycles'])==len(cyclic)
  for comp,cycle in zip(cyclic,g['cycles']):
   assert cycle[0]==cycle[-1]==min(comp) and len(set(cycle[:-1]))==len(cycle)-1 and set(cycle)<=set(comp)
   assert all((a,b) in ee for a,b in zip(cycle,cycle[1:]))
   # All-pairs shortest distance independently verifies minimum cycle length through selected start.
   distance={(a,b):(1 if (a,b) in ee else 10000) for a in comp for b in comp}
   for k in comp:
    for a in comp:
     for b in comp:distance[a,b]=min(distance[a,b],distance[a,k]+distance[k,b])
   assert len(cycle)-1==distance[cycle[0],cycle[0]]
  if acyclic:
   order=g['topological_order'];assert sorted(order)==vs;rank={u:i for i,u in enumerate(order)};assert all(rank[a]<rank[b] for a,b in ee)
  else:assert g['topological_order'] is None
assert folios==folio_expected and len(edges)==len(edge_expected)==result['edge_rows']
for e in edges:assert e['support']==edge_expected[e['source'],e['panel'],e['scope'],e['a'],e['b']]
stream=io.StringIO();suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(m) for m in ['tests.test_exact_order','tests.test_atomic_units']);test=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(ROOT/'results/E049/v1/test_output.txt').write_text(stream.getvalue(),encoding='utf-8');assert test.wasSuccessful()
validation=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),occurrences=len(rows),edge_rows=len(edges),folio_rows=len(folios),transitive_closure_updates=closure_checks,tests=test.testsRun,verifier_sha256=sha('tools/verify_exact_order.py'),algorithm='Independent exhaustive ABA triples and Floyd-Warshall reachability/shortest lengths; source units checked against pinned mapping',main_holdout_used=False)
dump(ROOT/'results/E049/v1/validation.json',validation);print(validation)
