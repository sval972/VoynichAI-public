"""E050 independent bound/certificate replay without importing the bound implementation."""
import sys,io,unittest
from pathlib import Path
from collections import defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
prior=prior_checks();reg=load('data/metadata/E050_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
start=load('results/E050/v1/started.json');assert start['created_utc']>reg['frozen_utc']
for p,h in start['hashes'].items():assert sha(p)==h
source=readgz('results/E049/v1/occurrences.jsonl.gz');result=load('results/E050/v1/results.json');fol=[];pairs_checked=0;decisions_checked=0;words_sorted_checked=0
for key,summary in result['configurations'].items():
 s,p=key.split('|');rr=sorted([r for r in source if (r['source'],r['panel'])==(s,p)],key=lambda r:r['id']);by={r['id']:r for r in rr};b=load(f'results/E050/v1/{s}_{p}.json');mandatory=[r['id'] for r in rr if r['impossible']];eligible=[r['id'] for r in rr if not r['impossible']];assert mandatory==b['mandatory_ids']
 def prec(seq):
  # On feasible words, first positions determine every distinct-unit precedence.
  labels=set(seq);return {(a,c) for a in labels for c in labels if seq.index(a)<seq.index(c)}
 supports={}
 for id in eligible:
  for edge in prec(by[id]['units']):supports.setdefault(edge,[]).append(id)
 unordered={tuple(sorted(e)) for e in supports};ordered=sorted(unordered,key=lambda e:(-min(len(supports.get(e,[])),len(supports.get(e[::-1],[]))),e));used=set();expected_certs=[];processing=[]
 for a,c in ordered:
  left=[i for i in supports.get((a,c),[]) if i not in used];right=[i for i in supports.get((c,a),[]) if i not in used];n=min(len(left),len(right));processing.append(dict(a=a,b=c,initial_forward=len(supports.get((a,c),[])),initial_reverse=len(supports.get((c,a),[])),available_forward=len(left),available_reverse=len(right),paired=n))
  for j in range(n):
   x,y=left[j],right[j];assert x!=y and x not in used and y not in used;used|={x,y};ux,uy=by[x]['units'],by[y]['units'];assert ux.index(a)<ux.index(c) and uy.index(c)<uy.index(a);expected_certs.append(dict(a=a,b=c,forward_id=x,reverse_id=y,forward_positions=[ux.index(a),ux.index(c)],reverse_positions=[uy.index(c),uy.index(a)]));pairs_checked+=1
 assert b['certificates']==expected_certs and b['pair_processing']==processing and b['unpaired_ids']==[i for i in eligible if i not in used] and not used&set(mandatory)
 lower=len(mandatory)+len(expected_certs);assert b['lower_bound']==lower
 vertices=sorted({u for r in rr for u in r['units']});groups=defaultdict(list)
 for id in eligible:groups[tuple(by[id]['units'])].append(id)
 ordered_groups=sorted(groups,key=lambda u:(-len(groups[u]),u));assert len(ordered_groups)==len(b['upper_decisions']);edges=set();reach={u:set() for u in vertices};retained=[]
 for units,d in zip(ordered_groups,b['upper_decisions']):
  additions=prec(units)-edges;assert d['units']==list(units) and d['ids']==groups[units] and d['edge_additions']==[list(e) for e in sorted(additions)]
  trial={u:set(vs) for u,vs in reach.items()};cyclic=False
  for a,c in sorted(additions):
   if a==c or a in trial[c]:cyclic=True;break
   descendants=trial[c]|{c};predecessors=[u for u in vertices if u==a or a in trial[u]]
   for u in predecessors:trial[u].update(descendants)
  assert d['accepted']==(not cyclic)
  if not cyclic:
   assert not d['rejection_cycles'];edges.update(additions);reach=trial;retained.extend(groups[units])
  else:
   assert d['rejection_cycles']
   for cycle in d['rejection_cycles']:assert cycle[0]==cycle[-1] and len(cycle)>2 and all((a,c) in edges|additions for a,c in zip(cycle,cycle[1:]))
  decisions_checked+=1
 assert b['retained_ids']==sorted(retained) and b['exception_ids']==sorted(set(by)-set(retained));upper=len(rr)-len(retained);assert b['upper_bound']==upper and lower<=upper
 # Independent lexicographic topological order from retained direct edge set.
 remaining=set(vertices);order=[]
 while remaining:
  ready=sorted(u for u in remaining if not any(c==u and a in remaining for a,c in edges));assert ready;u=ready[0];order.append(u);remaining.remove(u)
 assert b['final_graph']['topological_order']==order and b['final_graph']['vertices']==vertices and b['final_graph']['feasible'];rank={u:i for i,u in enumerate(order)}
 for id in retained:
  seq=by[id]['units'];assert all(rank[a]<=rank[c] for a,c in zip(seq,seq[1:]));words_sorted_checked+=1
 assert b['tokens']==len(rr) and b['eligible_tokens']==len(eligible) and b['lower_fraction']==lower/len(rr) and b['upper_fraction']==upper/len(rr) and b['gap']==upper-lower
 exp={k:b[k] for k in ['tokens','eligible_tokens','lower_bound','upper_bound','lower_fraction','upper_fraction','gap']};exp.update(mandatory=len(mandatory),packed_pairs=len(expected_certs),unpaired=len(b['unpaired_ids']),accepted_groups=sum(d['accepted'] for d in b['upper_decisions']),rejected_groups=sum(not d['accepted'] for d in b['upper_decisions']));assert summary==exp
 for f in sorted({r['folio_group'] for r in rr}):
  ids={r['id'] for r in rr if r['folio_group']==f};fol.append(dict(source=s,panel=p,folio_group=f,tokens=len(ids),mandatory=len(ids&set(mandatory)),pair_members=len(ids&used),unpaired=len(ids-set(mandatory)-used),upper_retained=len(ids&set(retained)),upper_exempt=len(ids-set(retained))))
assert fol==load('results/E050/v1/folios.json')
stream=io.StringIO();suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(m) for m in ['tests.test_order_exception_bounds','tests.test_exact_order']);test=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(ROOT/'results/E050/v1/test_output.txt').write_text(stream.getvalue(),encoding='utf-8');assert test.wasSuccessful()
v=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),contradictory_disjoint_pairs=pairs_checked,upper_group_decisions=decisions_checked,retained_words_sorted_checked=words_sorted_checked,folio_rows=len(fol),tests=test.testsRun,verifier_sha256=sha('tools/verify_order_exception_bounds.py'),scope='Deterministic packing replay, independent incremental reachability and explicit feasible orders; bounds not optima',main_holdout_used=False);dump(ROOT/'results/E050/v1/validation.json',v);print(v)
