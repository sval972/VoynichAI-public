from pathlib import Path
from collections import defaultdict,Counter
from fractions import Fraction
from itertools import product
import sys,time,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,readgz,dump,sha,prior_checks
from tools.research_checkpoint_helpers import check_guard

started=time.perf_counter();R=Path('results/E302/v1');meta=load('data/metadata/E302_preregistration.json');areg=load('data/metadata/E302_audit_registration.json')
for p,h in {**meta['code'],**meta['inputs'],meta['protocol']:meta['sha256'],**areg['code']}.items():assert sha(p)==h,p
assert check_guard('E302_training_source_inventory_v1')['worker_returncode']==0
prior=prior_checks();numerical=time.perf_counter();inp=load('data/metadata/E301_study_input.json');wc=inp['word_counts'];snap=inp['source_snapshot'];A=tuple(snap['alphabet']);tokens=A+(None,);alpha=Fraction(*snap['alpha']);table=defaultdict(Counter);charcounts=Counter()
for w,n in wc.items():
 seq=(None,None)+tuple(w)+(None,)
 for pos in range(2,len(seq)):table[seq[pos-2:pos]][seq[pos]]+=n
 charcounts.update({c:w.count(c)*n for c in set(w)})
saved_counts={tuple(r['context']):{e['token']:e['count'] for e in r['counts']} for r in snap['contexts']};assert {ctx:dict(row) for ctx,row in table.items()}==saved_counts
assert snap==readgz('results/E269/v1/canonical_source_models.jsonl.gz')[0]['source']
allctx=[(None,None)]+[(None,c) for c in A]+list(product(A,repeat=2));bindings=readgz(R/'context_bindings.jsonl.gz');counts=readgz(R/'count_rows.jsonl.gz');probs=readgz(R/'probability_rows.jsonl.gz');assert [tuple(b['context']) for b in bindings]==allctx
crows=[tuple(r['counts']) for r in counts];prows=[tuple(Fraction(*p) for p in r['probabilities']) for r in probs];assert [r['row_id'] for r in counts]==list(range(len(crows))) and [r['row_id'] for r in probs]==list(range(len(prows)))
assert len(set(crows))==len(crows) and len(set(prows))==len(prows);assert all(len(row)==len(tokens) and min(row)>0 and sum(row,Fraction())==1 for row in prows)
checked=0;row_expected={};cidseen=set();pidseen=set()
for b in bindings:
 ctx=tuple(b['context']);crow=tuple(table.get(ctx,{}).get(t,0) for t in tokens);cid=b['count_row_id'];pid=b['probability_row_id'];assert crows[cid]==crow
 if cid not in row_expected:
  denom=sum(crow)+alpha*len(tokens);row_expected[cid]=tuple((v+alpha)/denom for v in crow)
 assert prows[pid]==row_expected[cid];checked+=len(tokens);cidseen.add(cid);pidseen.add(pid)
assert cidseen==set(range(len(crows))) and pidseen==set(range(len(prows)))
chars=readgz(R/'characters.jsonl.gz');assert [r['character'] for r in chars]==list(A)
for r in chars:
 c=r['character'];assert r==dict(character=c,codepoint=ord(c),name=unicodedata.name(c,'<UNNAMED>'),category=unicodedata.category(c),combining=unicodedata.combining(c),weighted_count=charcounts[c])
relations=readgz(R/'word_transform_relations.jsonl.gz');assert len(relations)==3*len(wc);transform_stats={}
for k in ('NFC','NFC_CASEFOLD','NFKC_CASEFOLD'):
 rows=[r for r in relations if r['candidate']==k];assert len(rows)==len(wc) and {r['original']:r['count'] for r in rows}==wc
 grp=defaultdict(list);outA=set();changed=0
 for r in rows:
  expected=unicodedata.normalize('NFKC' if k.startswith('NFKC') else 'NFC',r['original'])
  if k.endswith('CASEFOLD'):expected=expected.casefold()
  assert r['transformed']==expected and r['status']=='NOT_ADOPTED';grp[expected].append(dict(original=r['original'],count=r['count']));outA.update(expected);changed+=r['count']*(r['original']!=expected)
 collisions=[dict(transformed=w,originals=members) for w,members in sorted(grp.items()) if len(members)>1];assert collisions==readgz(R/(k+'_collisions.jsonl.gz'))
 transform_stats[k]=dict(status='NOT_ADOPTED',output_alphabet=len(outA),distinct_outputs=len(grp),changed_weighted_occurrences=changed,weighted_occurrences=sum(wc.values()),collision_groups=len(collisions),original_types_in_collision_groups=sum(len(r['originals']) for r in collisions))
s=load(R/'summary.json');mass=sum(charcounts.values());ordered=sorted(charcounts.values(),reverse=True)
def coverage(pct):
 acc=0
 for i,n in enumerate(ordered,1):
  acc+=n
  if acc*100>=pct*mass:return i
cattypes=dict(sorted(Counter(r['category'] for r in chars).items()));catmass=dict(sorted((cat,sum(r['weighted_count'] for r in chars if r['category']==cat)) for cat in cattypes));dense=len(allctx)*len(tokens);shared=len(prows)*len(tokens)+len(allctx)
expected=dict(source_input_sha256=sha('data/metadata/E301_study_input.json'),unicode_version=unicodedata.unidata_version,source_alphabet=len(A),tokens_including_EOS=len(tokens),required_contexts=len(allctx),observed_contexts=len(table),word_types=len(wc),weighted_words=sum(wc.values()),weighted_characters=mass,source_events=sum(sum(r.values()) for r in table.values()),category_type_counts=cattypes,category_weighted_counts=catmass,alphabet_for_95pct_character_mass=coverage(95),alphabet_for_99pct_character_mass=coverage(99),unique_count_rows=len(crows),unique_probability_rows=len(prows),unique_fraction_values=len({p for row in prows for p in row}),dense_probability_entries=dense,shared_probability_entries_plus_context_pointers=shared,shared_entry_ratio=shared/dense,transformations=transform_stats,no_source_model_or_tokenization_change=True,no_decoder_memory_or_runtime_claim=True)
for key,v in expected.items():assert s[key]==v,(key,s[key],v)
g=dict(original_inventory_context_events_retained=set(charcounts)==set(A) and len(A)==130 and expected['source_events']==snap['total_training_events'],positive_normalized_exact_rows=True,shared_probability_entries_and_context_pointers_le_35pct=shared*100<=dense*35,all_transform_relations_mass_retained_not_adopted=len(relations)==len(wc)*3 and all(t['weighted_occurrences']==sum(wc.values()) for t in transform_stats.values()))
assert s['predictions']==g and s['joint_descriptive_pass']==all(g.values())
binding=load(R/'execution_binding.json');assert binding['registration_sha256']==sha('data/metadata/E302_preregistration.json') and binding['code_sha256']==meta['code']['tools/run_E302_training_source_inventory.py'] and binding['input_sha256']==expected['source_input_sha256']
dump(R/'validation.json',dict(status='pass',all_source_context_probability_entries_checked=checked,word_transform_relations_checked=len(relations),character_rows_checked=len(chars),prior_unique_hash_checks=len(prior),predictions=g,joint_descriptive_pass=all(g.values()),same_runtime_Unicode_library=True,no_import_of_producer_or_reverse_kernel=True,numerical_seconds=time.perf_counter()-numerical,total_seconds=time.perf_counter()-started))
print(load(R/'validation.json'))
