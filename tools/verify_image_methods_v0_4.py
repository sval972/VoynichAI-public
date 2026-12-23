"""Verify the additive internal methods manuscript against sealed numeric sources."""
from pathlib import Path
from datetime import datetime,timezone
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('papers/image_controls/v0.4');assert not (O/'validation.json').exists();b=load(O/'evidence_bindings.json');p=O/'manuscript.md';text=p.read_text(encoding='utf-8');assert sha(p)==b['manuscript_sha256'] and sha('papers/image_controls/v0.3/manuscript.md')==b['original_v0_3_sha256']
for file,h in b['source_hashes'].items():assert sha(file)==h,file
rows=[]
for eid,version,N,C in (('E169','v3',92,30),('E172','v1',176,32)):
 A=load(f'results/{eid}/{version}/macro_metrics.json');B=load(f'results/{eid}/{version}/background_totals.json')
 for arm in ('paired_coarse','paired_fine'):
  cer=next(z['source_macro_CER'] for z in A if (z['arm'],z['mode'])==(arm,'beam32'));n=next(z['nonempty_outputs'] for z in B if (z['arm'],z['mode'])==(arm,'beam32'));rows.append([eid,arm,str(N),str(C),f'{100*cer:.4f}%',str(n)])
assert b['table_rows']==rows
for row in rows:assert text.count('| '+' | '.join(row)+' |')==1
ready=load('results/E170/v1/source_summaries.json');assert [z['new_contract_ready'] for z in ready]==[73,48,41,14] and sum(z['new_contract_target_codepoints'] for z in ready)==3917
M=load('results/E172/v1/metrics.json');assert all(sum(z['CER']>.5 for z in M if z['arm']==arm and z['mode']=='beam32' and z['role'].startswith('fit'))==2 for arm in ('paired_coarse','paired_fine'));v=load('results/E172/v1/validation.json');assert (v['replayed_updates'],v['checkpoints_verified'],v['outputs_verified'],v['independent_graph_probabilities'],v['pruned_prefix_bounds'])==(153600,31,2048,4096,32768);e=load('results/E173/v1/explanatory_edition.json');assert e['one_nonblank_frame_each'] and e['all_frame_blank_positive_singleton_cases']==0 and e['failed_cases']==3;assert load('results/E171/v1/summary.json')['enumerated_paths']==101472
assert '## Plain-language explanation' in text and 'Unpublished and not ready for submission' in text and 'no algorithm or combinatorial novelty is claimed' in text
links=0
for link in re.findall(r'\]\(([^)]+)\)',text):
 if '://' not in link:assert (p.parent/link).exists(),link
 links+=1
prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),created_utc=datetime.now(timezone.utc).isoformat(),manuscript_sha256=sha(p),source_bindings=len(b['source_hashes']),numeric_table_cells=16,table_rows=4,links_checked=links,prior_unique_hash_checks=len(prior),claim_scope='unpublished synthesis; no new experiment, novelty or glyph/translation proof'))
print(load(O/'validation.json'))
