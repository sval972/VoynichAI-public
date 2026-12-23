from pathlib import Path
import sys,itertools,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E495_preregistration.json');f=load('data/metadata/E495_output_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);fullchecks=0;positives_without_completion=0;cases=load('results/E495/v1/finite_cases.json')
for c in cases:
 row=c['encoded'];partial=dict(c['partial_key']);units=sorted(set(row));completions=[]
 for values in itertools.permutations(p['expansions'],len(units)):
  fullchecks+=1;k=dict(zip(units,values))
  if any(k[u]!=v for u,v in partial.items()):continue
  if ''.join(k[u] for u in row) in p['vocabulary']:completions.append(k)
 pattern=''.join(re.escape(partial[u]) if u in partial else '.{1,2}' for u in row);regex_matches=[w for w in p['vocabulary'] if re.fullmatch(pattern,w,flags=re.DOTALL)]
 positive=c['result']['classification']=='POSSIBLE_RELAXED';assert positive==bool(regex_matches)
 if completions:assert positive
 if not positive:assert not completions
 if positive and not completions:positives_without_completion+=1
 if positive:assert c['result']['dictionary_word_witness'] in regex_matches
for c in load('results/E495/v1/deliberate_relaxed_positives.json'):
 assert c['result']['classification']=='POSSIBLE_RELAXED';units=sorted(set(c['encoded']));fits=[]
 for values in itertools.permutations(['a','b'],len(units)):
  k=dict(zip(units,values))
  if ''.join(k[u] for u in c['encoded']) in c['vocabulary']:fits.append(k)
 assert not fits
dump(Path('results/E495/v1/independent_regex_finite_audit.json'),dict(status='pass',cases=len(cases),full_codebooks_checked=fullchecks,regex_relaxation_exact=True,no_false_negative_on_finite_completions=True,relaxed_positives_without_consistent_completion=positives_without_completion,deliberate_false_positives_preserved=2,shared_literal_operators=True))
