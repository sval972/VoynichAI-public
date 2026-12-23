"""E205 fixed literal TRAIN/archive and source-codebook contract; no language or key inference."""
from collections import defaultdict,Counter
import hashlib,json,random
from src.statistics.naibbe_table_audit import ACTIVE
from src.statistics.reading_graph import ReadingGraph
VIEWS=tuple(f'{w}_{p}' for w in ('ZL','IT') for p in ('strict-v1','uncertain-split-v1','uncertain-join-v1'))
SEEDS=tuple(range(205003,205022))
SUMMARY_FIELDS=('ciphertext','paths','minimum_components','maximum_components','minimum_plaintext_length','maximum_plaintext_length','lexical_minimum','lexical_maximum','supported','readable_nonempty','unique_plaintext')
SYNTAX_FIELDS=tuple(k for k in SUMMARY_FIELDS if k not in ('ciphertext','lexical_minimum','lexical_maximum'))
REVERSE_LABELS=dict(zip(ACTIVE,reversed(ACTIVE)))
def label_permute(text):
 if any(c not in REVERSE_LABELS for c in text):raise ValueError('canonical labels only')
 return ''.join(REVERSE_LABELS[c] for c in text)
def source_books(unigrams,bigrams):
 maps={k:defaultdict(set) for k in ('v1','v2')};variants={k:defaultdict(list) for k in maps}
 def add(model,x,codes):
  if not x['ciphertext'] or not x['plaintext'] or any(c not in ACTIVE for c in x['plaintext']):raise ValueError('qualified canonical edge')
  maps[model][x['ciphertext']].add(x['plaintext']);variants[model][x['ciphertext']].append(dict(plaintext=x['plaintext'],codes=codes))
 for x in unigrams:
  if x['active']:
   for model in maps:add(model,x,[x['code']])
 for x in bigrams:
  if x['active']:
   if x['v1_accepted']:add('v1',x,[x['prefix_code'],x['suffix_code']])
   if x['v2_safe']:add('v2',x,[x['prefix_code'],x['suffix_code']])
 books={k:{g:sorted(values) for g,values in sorted(m.items())} for k,m in maps.items()};permuted={k:{g:sorted({label_permute(p) for p in values}) for g,values in m.items()} for k,m in books.items()};return books,permuted,{k:dict(v) for k,v in variants.items()}
def validate_rows(rows,split,folds):
 if not isinstance(rows,list) or not 1<=len(rows)<=100000:raise ValueError('bounded nonempty archive')
 previous=None;closed=set();next_index=0
 for x in rows:
  required={'page','folio_group','fold','token','length','locus_id','token_index'}
  if not isinstance(x,dict) or not required<=set(x):raise ValueError('archive fields')
  group=x['folio_group'];page=x['page'];word=x['token'];line=x['locus_id']
  if group not in split or split[group]['split']!='train' or group not in folds or page not in split[group]['pages']:raise ValueError('TRAIN role/page')
  if type(x['fold']) is not int or x['fold']!=folds[group]:raise ValueError('fixed fold')
  if not isinstance(word,str) or not 1<=len(word)<=256 or type(x['length']) is not int or x['length']!=len(word):raise ValueError('literal word/length')
  if not isinstance(line,str) or not line.startswith(page+'.') or type(x['token_index']) is not int or not 0<=x['token_index']<512:raise ValueError('line/position')
  if line!=previous:
   if previous is not None:closed.add(previous)
   if line in closed:raise ValueError('line reentry')
   next_index=0;previous=line
  if x['token_index']!=next_index:raise ValueError('ordered contiguous positions')
  next_index+=1
 return rows

def layout_fingerprint(rows):
 keys=('page','folio_group','fold','locus_id','token_index','token','length');layout=[{k:x[k] for k in keys} for x in rows];return hashlib.sha256(json.dumps(layout,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def permuted_word(word,seed):
 if seed not in SEEDS or not isinstance(word,str) or not word:raise ValueError('fixed seed/literal token')
 digest=hashlib.sha256(('E205|'+str(seed)+'|'+word).encode('utf8')).digest();rng=random.Random(int.from_bytes(digest,'big'));chars=list(word);rng.shuffle(chars);out=''.join(chars);assert len(out)==len(word) and Counter(out)==Counter(word);return out

def summary(graph):return {k:graph[k] for k in SUMMARY_FIELDS}
def assert_label_invariant(original,permuted):
 if original['ciphertext']!=permuted['ciphertext'] or any(original[k]!=permuted[k] for k in SYNTAX_FIELDS) or original['forward_path_counts']!=permuted['forward_path_counts']:raise AssertionError('label syntax mismatch')
 for a,b in zip(original['node_states'],permuted['node_states']):
  if any(a[k]!=b[k] for k in ('paths','minimum_components','maximum_components','minimum_plaintext_length','maximum_plaintext_length')) or (a['lexical_minimum']==a['lexical_maximum'])!=(b['lexical_minimum']==b['lexical_maximum']):raise AssertionError('node invariance')
 a=sorted((x['start'],x['end'],label_permute(x['plaintext']),x['active']) for x in original['edges']);b=sorted((x['start'],x['end'],x['plaintext'],x['active']) for x in permuted['edges']);assert a==b

def aggregate(rows,lookup):
 out=Counter({k:0 for k in ('occurrences','supported_tokens','one_component_tokens','at_most_two_component_tokens','unparseable_tokens','unique_plaintext_supported_tokens','ambiguous_plaintext_supported_tokens','minimum_components_sum_on_supported')});components=Counter();paths=Counter()
 for x in rows:
  z=lookup[x['token']];out['occurrences']+=1;out['supported_tokens']+=int(z['supported']);out['one_component_tokens']+=int(z['supported'] and z['minimum_components']==1);out['at_most_two_component_tokens']+=int(z['supported'] and z['minimum_components']<=2);out['unparseable_tokens']+=int(not z['supported']);out['unique_plaintext_supported_tokens']+=int(z['supported'] and z['unique_plaintext']);out['ambiguous_plaintext_supported_tokens']+=int(z['supported'] and not z['unique_plaintext']);out['minimum_components_sum_on_supported']+=z['minimum_components'] or 0;components[str(z['minimum_components']) if z['supported'] else 'unknown']+=1;paths[str(z['paths'])]+=1
 return dict(**dict(out),types=len({x['token'] for x in rows}),minimum_component_histogram=dict(sorted(components.items())),labeled_path_count_histogram=dict(sorted(paths.items(),key=lambda x:int(x[0]))))
