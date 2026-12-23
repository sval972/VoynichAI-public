from fractions import Fraction as F
from collections import Counter
from tools.run_positional_inventory import load
from tools.E205_codebook_helpers import source_books
from tools.E212_context_helpers_v2 import odds,exact_distance
from src.statistics.component_channel_graph import ComponentChannelGraph
from src.statistics.stream_mass_certificates import classify
KEYS=('language','version','rate','kind','arm')
ARMS=('UNIFORM','MATCHING_UNIGRAM','MATCHING_BIGRAM','OTHER_LANGUAGE_BIGRAM')
def books():
 import json
 from pathlib import Path
 u=[json.loads(x) for x in Path('results/E201/v1/unigrams.jsonl').read_text(encoding='utf-8').splitlines()];b=[json.loads(x) for x in Path('results/E201/v1/bigrams.jsonl').read_text(encoding='utf-8').splitlines()];return source_books(u,b)[0]
def model_spec(lang,arm):return ('EN' if lang=='LA' else 'LA') if arm=='OTHER_LANGUAGE_BIGRAM' else lang,'uniform' if arm=='UNIFORM' else 'unigram' if arm=='MATCHING_UNIGRAM' else 'bigram'
def cache():
 b=books();counts=load('results/E212/v2/context_counts.json');out={}
 for version in ('v1','v2'):
  for lang in ('LA','EN'):
   for arm in ARMS:
    source,kind=model_spec(lang,arm)
    for rate in ('0','0.03'):out[version,lang,arm,rate]=ComponentChannelGraph(b[version],*odds(counts[source],kind),F(0) if rate=='0' else F(3,100))
 return out

def strata(rows):
 result=[]
 for key in sorted({tuple(z[x] for x in KEYS) for z in rows}):
  rr=[z for z in rows if tuple(z[x] for x in KEYS)==key];n=len(rr)
  result.append(dict(zip(KEYS,key),messages=n,target_characters=sum(z['target_length'] for z in rr),edit_errors=sum(z['edit_errors'] for z in rr),CER=sum(z['edit_errors'] for z in rr)/sum(z['target_length'] for z in rr),exact_messages=sum(z['exact'] for z in rr),unknown_messages=sum(z['unknown'] for z in rr),known_truth_missing=sum(not z['known_truth_retained'] for z in rr),decoded_characters=sum(z['decoded_length'] for z in rr),old_edit_errors=sum(z['old_edit_errors'] for z in rr),edit_error_delta=sum(z['edit_errors']-z['old_edit_errors'] for z in rr),mass_categories=dict(sorted(Counter(z['mass_certificate']['category'] for z in rr).items())),truth_majority_certificates=sum(z['mass_certificate']['truth_unique_mass_maximizer_certified'] for z in rr)))
 return result

def gates(rows,stats):
 def get(l,v,a):return next(z for z in stats if tuple(z[x] for x in KEYS)==(l,v,'0.03','natural',a))
 return dict(all_v2_zero_exact=all(z['exact'] for z in rows if z['version']=='v2' and z['rate']=='0'),matching_below_E212_each=all(get(l,v,'MATCHING_BIGRAM')['edit_errors']<get(l,v,'MATCHING_BIGRAM')['old_edit_errors'] for l in ('LA','EN') for v in ('v1','v2')),ten_percent_each=all(get(l,v,'MATCHING_BIGRAM')['CER']<=.1 for l in ('LA','EN') for v in ('v1','v2')),all_truth_retained=all(z['known_truth_retained'] for z in rows),matching_below_other_each=all(get(l,v,'MATCHING_BIGRAM')['CER']<get(l,v,'OTHER_LANGUAGE_BIGRAM')['CER'] for l in ('LA','EN') for v in ('v1','v2')))