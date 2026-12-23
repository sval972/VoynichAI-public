from pathlib import Path
from functools import lru_cache
import sys
sys.path.insert(0,str(Path.cwd()));sys.path.insert(0,str((Path.cwd()/'envs/E517_indic_transliteration/lib').resolve()))
from indic_transliteration import sanscript
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E518_preregistration.json');verify_bindings(p['bindings']);verify_bindings(p['runtime_bindings']);verify_bindings(load('data/metadata/E518_output_binding_v1.json')['bindings']);o=Path('results/E518/v1');inventories=load(o/'inventory_snapshot.json')
def independent_tokens(name):
 s=sanscript.SCHEMES[name];tokens={v for k in ['vowels','vowel_marks','consonants','extra_consonants','yogavaahas','virama','accents'] for v in s.get(k,{}).values() if v}
 for k in ['ॐ','ऽ']:
  if s.get('symbols',{}).get(k):tokens.add(s['symbols'][k])
 roots=set(tokens)
 for k,values in s.get('alternates',{}).items():
  if k in roots:tokens.update(v for v in values if v)
 return sorted(tokens,key=lambda t:(len(t),t))
assert independent_tokens('iast')==inventories['IAST'] and independent_tokens('devanagari')==inventories['DEVANAGARI']
def feasible(text,tokens):
 @lru_cache(None)
 def visit(suffix):
  if suffix=='':return True
  return any(suffix.startswith(t) and visit(suffix[len(t):]) for t in tokens)
 return visit(text)
accepted=refused=0
for r in load(o/'cases.json'):
 source,target=('iast','devanagari') if r['direction']=='IAST_TO_DEVA' else ('devanagari','iast');text=r['input'];sourcevalid=feasible(text,independent_tokens(source));output=sanscript.transliterate(text,source,target) if sourcevalid else None;targetvalid=bool(output) and feasible(output,independent_tokens(target)) if sourcevalid else False;reverse=sanscript.transliterate(output,target,source) if targetvalid else None;should=sourcevalid and targetvalid and reverse==text
 assert (r['classification']=='ACCEPTED_LITERAL_ROUNDTRIP')==should
 if should:assert r['output']==output and r['reverse']==text;accepted+=1
 else:
  reason='SOURCE_REPERTOIRE' if not sourcevalid else 'TARGET_REPERTOIRE' if not targetvalid else 'NONEXACT_ROUNDTRIP';assert r['reason']==reason;refused+=1
dump(o/'independent_recursive_codec_audit.json',dict(status='pass',cases=accepted+refused,accepted=accepted,refused=refused,independent_suffix_inventory_match=True,shared_pinned_library_conversion=True,not_independent_phonetic_truth=True,no_natural_inputs_or_scores=True))
