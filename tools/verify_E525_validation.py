from pathlib import Path
from collections import Counter
from functools import lru_cache
import sys,json,math,gzip,hashlib,unicodedata,itertools
sys.path.insert(0,str(Path.cwd()));sys.path.insert(0,str((Path.cwd()/'envs/E517_indic_transliteration/lib').resolve()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.conllu_surface_preserving import parse_document
from src.corpus.strict_script_correspondence import convert_literal
p=load('data/metadata/E525_preregistration.json');verify_bindings(p['bindings']);verify_bindings(p['runtime_bindings']);verify_bindings(load('data/metadata/E525_source_binding_v1.json')['bindings']);verify_bindings(load('data/metadata/E525_output_binding_v1.json')['bindings']);o=Path('results/E525/v1');ledger=load('results/E510/v1/document_role_ledger.json')['rows'];assert p['folders']==sorted([r for r in ledger if r['role']=='PRIOR_VAL'],key=lambda r:r['path'])[:8];m=load('results/E522/v1/frozen_fitted_model.json');codes={c:i for i,c in enumerate(m['alphabet'])};end=len(codes);unknown=end+1;V=end+2;counts={tuple(r['context']):dict(r['counts']) for r in m['rows']};training=[r['scoring_text'] for r in load('results/E520/v1/external_scoring_segments.json')];frequency=Counter(''.join(training));totals={n:dict(total=0.,events=0,unknown=0) for n in [0,2,5]};checked=0;sourcebytes=0;receipts=load(o/'source_receipts.json')
for receipt in receipts:
 path=receipt.get('raw_path',receipt['partial_path']);expected_hash=receipt.get('sha256',receipt.get('partial_sha256'))
 if expected_hash is None:assert not Path(path).exists()
 else:assert sha(path)==expected_hash
@lru_cache(maxsize=200000)
def probability(context,event):
 value=(counts[()].get(event,0)+.5)/(sum(counts[()].values())+.5*V)
 for n in range(1,len(context)+1):
  row=counts.get(context[-n:],{});value=(row.get(event,0)+5*value)/(sum(row.values())+5)
 return value
for case in load(o/'source_cases.json'):
 i=case['case'];assert case['folder']==p['folders'][i];listing=next((r for r in receipts if r['tag']==f'case_{i}_listing'),None)
 if listing and listing['status']=='pass_source':
  entries=load(listing['raw_path']);eligible=sorted([r for r in entries if r['type']=='file' and r['name'].endswith('.conllu')],key=lambda r:r['name'])
  if case['selected'] is not None:assert case['selected']=={k:eligible[0][k] for k in ['name','path','type','sha','size']}
 if case['body'] is None:continue
 body=Path(case['body']['raw_path']).read_bytes();sourcebytes+=len(body);assert sha(case['body']['raw_path'])==case['body']['sha256'] and hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()==case['selected']['sha'];parsed=load(o/f'case_{i}_preserved_projection.json');assert parsed==parse_document(body.decode('utf8')) and ''.join(r for b in parsed['blocks'] for r in b['raw_lines']).encode('utf8')==body
 blocks=[b for b in parsed['blocks'] if b['status'] not in ['SEPARATOR','DOCUMENTARY_ONLY']][:100];saved_prefix=load(o/f'case_{i}_fixed_prefix_dispositions.json');assert len(saved_prefix)==len(blocks);accepted=[]
 for b,r in zip(blocks,saved_prefix):
  assert r['block_ordinal']==b['block_ordinal'] and r['source_line_ordinals']==b['source_line_ordinals'];eligible=b['status']=='ACCEPTED_STRUCTURAL_FORM' and b['comment_vs_reconstruction']=='EXACT_SOURCE_LAYER_AGREEMENT'
  checks=[convert_literal(t['FORM'],'IAST_TO_DEVA',256) for t in b['surface_tokens']] if eligible else [];assert r['word_checks']==checks;keep=bool(checks) and all(c['classification']=='ACCEPTED_LITERAL_ROUNDTRIP' for c in checks)
  assert (r['status']=='ADMITTED_FIXED_PREFIX_CONTEXT')==keep
  if keep:
   words=[c['output'] for c in checks];assert r['words']==words and r['text']==' '.join(words);accepted.append(r)
  else:assert r['words'] is None and r['text'] is None
 texts=[r['text'] for r in accepted];target=Counter(''.join(texts));letters=sorted(c for c,n in frequency.items() if n>=20 and target[c]>0 and unicodedata.category(c)[0]=='L');pairs=[]
 for a,b in itertools.combinations(letters,2):pairs.append(dict(pair=[a,b],selection_digest=hashlib.sha256(('E524_SWAP_SELECTION_V1\0'+case['folder']['group_id']+'\0'+a+'\0'+b).encode('utf8')).hexdigest(),training_counts=[frequency[a],frequency[b]],evaluation_counts=[target[a],target[b]]))
 pairs.sort(key=lambda r:(r['selection_digest'],r['pair']));plan=load(o/f'case_{i}_frozen_pair_plan.json');assert plan['eligible']==pairs and plan['selected']==pairs[:64]
 if not texts:continue
 candidates=load(o/f'case_{i}_candidate_inputs.json');expected=[('ORACLE_TRUTH',None)]+[(f'SWAP_{j:02d}',r['pair']) for j,r in enumerate(pairs[:64])];assert len(candidates)==len(expected);saved=[json.loads(line) for line in gzip.decompress((o/f'case_{i}_segment_scores.jsonl.gz').read_bytes()).decode('utf8').splitlines()];ix={(r['identity'],r['order'],r['block_ordinal']):r['result'] for r in saved};assert len(ix)==len(saved)==len(candidates)*3*len(accepted);aggregates=load(o/f'case_{i}_aggregate_scores.json')
 for candidate,(identity,pair) in zip(candidates,expected):
  assert candidate['identity']==identity and candidate['pair']==pair;mapping={} if pair is None else {ord(pair[0]):pair[1],ord(pair[1]):pair[0]};assert candidate['segments']==[dict(block_ordinal=r['block_ordinal'],text=r['text'].translate(mapping)) for r in accepted]
  for order in [0,2,5]:
   values=[];events_total=unknown_total=0
   for segment in candidate['segments']:
    text=segment['text'];events=[codes.get(c,unknown) for c in text]+[end];padded=[-1]*order+events;value=math.fsum(math.log(probability(tuple(padded[j:j+order]),c)) for j,c in enumerate(events));r=ix[identity,order,segment['block_ordinal']];assert r['events']==len(events) and r['unknown_occurrences']==sum(c==unknown for c in events) and math.isclose(r['log_probability'],value,abs_tol=1e-7,rel_tol=1e-12);values.append(value);events_total+=len(events);unknown_total+=sum(c==unknown for c in events);checked+=1
   total=math.fsum(values);r=next(r for r in aggregates if r['identity']==identity and r['order']==order);assert math.isclose(r['total_log_probability'],total,abs_tol=1e-7,rel_tol=1e-12) and r['total_events']==events_total and r['unknown_occurrences']==unknown_total and math.isclose(r['mean_log_probability'],total/events_total,abs_tol=1e-9)
   if identity=='ORACLE_TRUTH':totals[order]['total']+=total;totals[order]['events']+=events_total;totals[order]['unknown']+=unknown_total
 assert len({r['total_events'] for r in aggregates})==1
 for r in load(o/f'case_{i}_summary.json')['rankings']:
  actual=next(x for x in aggregates if x['identity']=='ORACLE_TRUTH' and x['order']==r['order']);wrong=[x for x in aggregates if x['identity']!='ORACLE_TRUTH' and x['order']==r['order']];value=actual[r['field']];best=max(x[r['field']] for x in wrong);assert r['oracle_rank_min']==1+sum(x[r['field']]>value+1e-8 for x in wrong) and r['oracle_strictly_best']==(value>best+1e-8) and r['best_wrong']==[x['identity'] for x in wrong if abs(x[r['field']]-best)<=1e-8]
 print(dict(audited_case=i,segment_scores=checked),flush=True)
summary=load(o/'summary.json')
for order in [0,2,5]:
 saved=summary['aggregate_truth'][str(order)];assert saved['events']==totals[order]['events'] and saved['unknown']==totals[order]['unknown'] and math.isclose(saved['total'],totals[order]['total'],abs_tol=1e-7,rel_tol=1e-12)
dump(o/'independent_frozen_validation_audit.json',dict(status='pass',selected_sources=8,raw_body_bytes=sourcebytes,segment_scores=checked,shared_qualified_parser_and_converter=True,independent_source_selection_swap_and_probability_arithmetic=True,no_model_or_validation_tuning=True,native_FINAL_old_reference_protected_values=0))
