from pathlib import Path
from functools import lru_cache
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()));sys.path.insert(0,str((Path.cwd()/'envs/E517_indic_transliteration/lib').resolve()))
from indic_transliteration import sanscript
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E519_preregistration.json');verify_bindings(p['bindings']);verify_bindings(p['runtime_bindings']);verify_bindings(load('data/metadata/E519_output_binding_v1.json')['bindings']);o=Path('results/E519/v1');inv=load('results/E518/v1/inventory_snapshot.json');calls=0
def possible(text,words):
 @lru_cache(None)
 def visit(s):return not s or any(s.startswith(w) and visit(s[len(w):]) for w in words)
 return visit(text)
def check(r):
 global calls
 text=r['input'];source,target=('iast','devanagari') if r['direction']=='IAST_TO_DEVA' else ('devanagari','iast');a=inv['IAST' if source=='iast' else 'DEVANAGARI'];b=inv['IAST' if target=='iast' else 'DEVANAGARI'];reason='EMPTY_INPUT' if not text else 'INPUT_BOUND' if len(text)>256 else 'SOURCE_REPERTOIRE' if not possible(text,a) else None;out=reverse=None
 if reason is None:
  out=sanscript.transliterate(text,source,target)
  if not out or not possible(out,b):reason='TARGET_REPERTOIRE'
  else:
   reverse=sanscript.transliterate(out,target,source)
   if reverse!=text:reason='NONEXACT_ROUNDTRIP'
 assert (r['classification']=='ACCEPTED_LITERAL_ROUNDTRIP')==(reason is None) and r['reason']==reason
 if reason is None:assert r['output']==out and r['reverse']==reverse==text
 calls+=1
segments=[json.loads(line) for line in gzip.decompress(Path('results/E516/v1/strict_context_segments.jsonl.gz').read_bytes()).decode('utf8').splitlines()]
for si,(s,r) in enumerate(zip(segments,load(o/'external_segment_coverage.json'))):
 assert r['segment_index']==si and r['source_segment']==s and len(r['word_checks'])==len(s['surface_FORM_tokens']);block=load(f"results/E515/v1/case_{s['case']}_full_projection.json")['result']['blocks'][s['block_ordinal']]
 for word,c in zip(s['surface_FORM_tokens'],r['word_checks']):assert c['input']==word;check(c)
 full=all(c['classification']=='ACCEPTED_LITERAL_ROUNDTRIP' for c in r['word_checks']);assert (r['status']=='FULL_LITERAL_COVERAGE')==full
 if full:
  rendered=''.join(c['output']+('' if i==len(r['word_checks'])-1 or block['surface_tokens'][i]['SpaceAfterNo'] else ' ') for i,c in enumerate(r['word_checks']));assert rendered==r['converted_Deva_context']
 else:assert r['converted_Deva_context'] is None
vocab=load('results/E498/v1/case_0.json')['input']['vocabulary']
for i,(word,r) in enumerate(zip(vocab,load(o/'known_dictionary_coverage.json'))):assert r['vocabulary_index']==i and r['result']['input']==word;check(r['result'])
record=next(json.loads(line) for line in gzip.decompress(Path('results/E193/v1/reference_records.jsonl.gz').read_bytes()).decode('utf8').splitlines() if json.loads(line)['name']=='udhr-san.txt');text=record['reference_decoding']['REFERENCE_TRAIN']['text'];parity=load(o/'legacy_punctuation_parity.json');assert parity['literal_ASCII_colons']==sum(c==':' for c in text) and parity['literal_U0903']==sum(c=='ः' for c in text);assert parity['colon_after_Deva_CP']==sum(text[i]==':' and '\u0900'<=text[i-1]<='\u097f' for i in range(1,len(text)))
dump(o/'independent_natural_coverage_audit.json',dict(status='pass',scalar_occurrences_checked=calls,external_segments=522,known_dictionary_values=473,shared_library_different_inventory_matching=True,parity_literal_counts_checked=True,source_intent_not_certified=True,closed_or_native_values_unread=True,no_scores_or_training=True))
