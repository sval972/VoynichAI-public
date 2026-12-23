from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
import sys,time,unicodedata as U
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.E269_control_spec import encode

def census():
 started=time.perf_counter(); inp=load('data/metadata/E301_study_input.json'); wc=inp['word_counts']; snap=inp['source_snapshot']; A=tuple(snap['alphabet']); tokens=(*A,None); alpha=F(*snap['alpha'])
 counts=defaultdict(Counter); freq=Counter(); events=0
 for w,n in wc.items():
  ctx=(None,None)
  for c in (*w,None):
   counts[ctx][c]+=n;events+=n
   if c is not None:freq[c]+=n
   ctx=(*ctx[1:],c)
 contexts=[(None,None)]+[(None,c) for c in A]+list(product(A,repeat=2)); crids={}; prids={}; cr=[];pr=[]; bindings=[]; values={}
 for ctx in contexts:
  row=tuple(counts.get(ctx,{}).get(c,0) for c in tokens)
  if row not in crids:crids[row]=len(cr);cr.append(row)
  cid=crids[row]
  # Probability equality is exact, even for count vectors with different totals.
  if cid not in values:
   den=sum(row)+alpha*len(tokens); vals=tuple((F(n)+alpha)/den for n in row);assert all(p>0 for p in vals) and sum(vals,F())==1
   if vals not in prids:prids[vals]=len(pr);pr.append(vals)
   values[cid]=prids[vals]
  bindings.append(dict(context=ctx,count_row_id=cid,probability_row_id=values[cid]))
 R=Path('results/E302/v1');R.mkdir(parents=True,exist_ok=False)
 savegz(R/'context_bindings.jsonl.gz',(encode(b) for b in bindings));savegz(R/'count_rows.jsonl.gz',(dict(row_id=i,counts=list(row)) for i,row in enumerate(cr)));savegz(R/'probability_rows.jsonl.gz',(dict(row_id=i,probabilities=encode(row)) for i,row in enumerate(pr)))
 chars=[dict(character=c,codepoint=ord(c),name=U.name(c,'<UNNAMED>'),category=U.category(c),combining=U.combining(c),weighted_count=freq[c]) for c in A];savegz(R/'characters.jsonl.gz',chars)
 relations=[]; transforms={}
 for kind in ('NFC','NFC_CASEFOLD','NFKC_CASEFOLD'):
  groups=defaultdict(list);outfreq=Counter();changed=0
  for w,n in sorted(wc.items()):
   out=U.normalize('NFC' if kind.startswith('NFC') else 'NFKC',w)
   if kind.endswith('CASEFOLD'):out=out.casefold()
   relations.append(dict(candidate=kind,original=w,count=n,transformed=out,status='NOT_ADOPTED'));groups[out].append(dict(original=w,count=n))
   changed+=n*(out!=w)
   for c in out:outfreq[c]+=n
  collisions=[dict(transformed=w,originals=members) for w,members in sorted(groups.items()) if len(members)>1]
  savegz(R/(kind+'_collisions.jsonl.gz'),collisions)
  transforms[kind]=dict(status='NOT_ADOPTED',output_alphabet=len(outfreq),distinct_outputs=len(groups),changed_weighted_occurrences=changed,weighted_occurrences=sum(wc.values()),collision_groups=len(collisions),original_types_in_collision_groups=sum(len(r['originals']) for r in collisions))
 savegz(R/'word_transform_relations.jsonl.gz',relations)
 def coverage(num,den):
  acc=0
  for k,n in enumerate(sorted(freq.values(),reverse=True),1):
   acc+=n
   if acc*den>=sum(freq.values())*num:return k
 dense=len(contexts)*len(tokens);shared=len(pr)*len(tokens)+len(contexts)
 gates=dict(original_inventory_context_events_retained=set(freq)==set(A) and len(A)==130 and events==snap['total_training_events'],positive_normalized_exact_rows=True,shared_probability_entries_and_context_pointers_le_35pct=shared*100<=dense*35,all_transform_relations_mass_retained_not_adopted=len(relations)==len(wc)*3 and all(t['weighted_occurrences']==sum(wc.values()) for t in transforms.values()))
 summary=dict(source_input_sha256=sha('data/metadata/E301_study_input.json'),unicode_version=U.unidata_version,source_alphabet=len(A),tokens_including_EOS=len(tokens),required_contexts=len(contexts),observed_contexts=len(counts),word_types=len(wc),weighted_words=sum(wc.values()),weighted_characters=sum(freq.values()),source_events=events,category_type_counts=dict(sorted(Counter(r['category'] for r in chars).items())),category_weighted_counts=dict(sorted(Counter({cat:sum(r['weighted_count'] for r in chars if r['category']==cat) for cat in {r['category'] for r in chars}}).items())),alphabet_for_95pct_character_mass=coverage(95,100),alphabet_for_99pct_character_mass=coverage(99,100),unique_count_rows=len(cr),unique_probability_rows=len(pr),unique_fraction_values=len({p for row in pr for p in row}),dense_probability_entries=dense,shared_probability_entries_plus_context_pointers=shared,shared_entry_ratio=shared/dense,transformations=transforms,predictions=gates,joint_descriptive_pass=all(gates.values()),numerical_seconds=time.perf_counter()-started,no_source_model_or_tokenization_change=True,no_decoder_memory_or_runtime_claim=True)
 dump(R/'summary.json',summary);dump(R/'execution_binding.json',dict(registration_sha256=sha('data/metadata/E302_preregistration.json'),code_sha256=sha(__file__),input_sha256=sha('data/metadata/E301_study_input.json')));print(summary)
if __name__=='__main__':census()
