from pathlib import Path
from datetime import datetime,timezone
import sys,re,math
ROOT=Path.cwd();sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,dump,sha,prior_checks
OUT=ROOT/'results/E110/v1';reg=load('data/metadata/E110_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
cells=load(OUT/'cells.json');assert len({c['id'] for c in cells})==len(cells)==144
by={c['id']:c for c in cells}
for c in cells:
 assert sha(c['source'])==c['sha256'];v=load(c['source'])
 for k in c['selector']:v=v[k]
 if c['divide_selector']:
  d=load(c['source'])
  for k in c['divide_selector']:d=d[k]
  v/=d
 assert v==c['value'];fmt=str(int(v)) if c['id'].split(':')[-1].startswith('rank_') else format(v,'.6f');assert fmt==c['display']
ss=['IT_EVA','IT_STA','ZL_EVA','ZL_STA'];expected={}
ks1=['actual_gain','reference_mean','rank_numerator','rank_denominator'];expected['T1']=([r['source'] for r in load('results/E104/v1/summary.json')],ks1)
expected['T2']=(ss,['positive_sum','negative_sum','mean']);expected['T3']=(ss,['CTX_minus_QY','CTX_minus_YEND','CTX_minus_EDGE','QY_minus_EDGE']);expected['T4']=(ss,['CTX_minus_A','CTX_minus_R','R_minus_A','A_minus_AR']);expected['T5']=(list(load('results/E108/v1/summary.json')),['CTX_minus_A','R_minus_A','A_minus_AR'])
md=Path('papers/boundary_prediction/v0.1/manuscript.md').read_text(encoding='utf-8');tables=load(OUT/'tables.json');nrows=0
for tid,(rows,cols) in expected.items():
 rr=[[r]+[by[f'{tid}:{r}:{k}']['display'] for k in cols] for r in rows];assert tables[tid]['rows']==rr
 for row in rr:assert md.count('| '+' | '.join(row)+' |')==1;nrows+=1
for s in ss:
 p=by[f'T2:{s}:positive_sum']['value'];n=by[f'T2:{s}:negative_sum']['value'];net=by[f'T2:{s}:mean']['value'];assert abs(p+n-net)<1e-12 and p>0>n
 for k in ['CTX_minus_A','CTX_minus_R']:
  vv=[by[f'FIG:{s}:{k}_fold{f}']['value'] for f in range(5)];assert abs(math.fsum(vv)/5-by[f'T4:{s}:{k}']['value'])<1e-12
assert '## Plain-language explanation' in md and '{{T' not in md
for label in ['T1','T2','T3','T4','T5']:assert len(tables[label]['headers'])==len(tables[label]['rows'][0])
for link in re.findall(r'\]\(([^)]+)\)',md):
 if '://' not in link:
  dest=(Path('papers/boundary_prediction/v0.1')/link).resolve();assert dest.exists() or dest==OUT/'validation.json'
smith=load('data/processed/E109_source_reading/smith_ponzi_preprint_pages.json')[0]['text'];tex=Path('data/processed/E109_source_reading/units_PAPER1_boundaries_publication.tex').read_text(encoding='utf-8')
assert 'Emma May Smith and Marco Ponzi' in smith and 'Liudmila Rozanova and Alexander Temerev' in tex
assert 'Smith, Emma May and Ponzi, Marco.' in md and 'Rozanova, Liudmila and Temerev, Alexander.' in md
review=load(OUT/'visual_review.json');assert review['inspected'] and sha(review['path'])==review['sha256']
prior=prior_checks();dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),numeric_cells=144,table_rows=nrows,table_count=5,figure_fold_cells=40,prior_unique_hash_checks=len(prior),main_holdout_used=False,new_model_fits=0,limitations='Independent selector/arithmetic/format replay; relies on sealed original scientific verification. Prose and visual judgments reviewed, not formally proved.'));print(load(OUT/'validation.json'))
