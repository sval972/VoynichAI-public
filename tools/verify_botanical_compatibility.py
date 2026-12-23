from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
OUT=Path('results/E126/v1');reg=load('data/metadata/E126_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['inputs'].items():assert sha(p)==h
keys=['E126_search1','E126_search2','E126_open1','E126_open2','E126_open3'];web={k:load(OUT/(k+'.json')) for k in keys};ops=load(OUT/'operations.json');assert ops['queries']==web['E126_search1']['queries']+web['E126_search2']['queries'] and len(ops['queries'])==ops['queries_used']==6;assert sum(len(web[k]['urls']) for k in keys if 'open' in k)==ops['web_opens']==8;assert ops['source_families']==3 and ops['reference_images_viewed']==0 and ops['download_candidates']==1 and ops['download_attempts']==2 and ops['successful_downloads']==ops['download_bytes']==0 and ops['TLS_validation_never_disabled']
for a,b in [('queries_used','queries'),('web_opens','web_opens'),('source_families','families'),('reference_images_viewed','reference_images'),('download_candidates','downloads'),('download_bytes','download_bytes')]:assert ops[a]<=reg['bounds'][b]
assert not Path('data/raw/E126_sources/flora_iberica_juniperus.pdf').exists()
for p in ['download_attempt_001.json','download_attempt_002.json']:
 d=load(OUT/p);assert d['outcome']=='failed' and reg['frozen_utc']<d['started_utc'];assert 'certificate' in d['error'].lower() or 'ssl' in d['error'].lower()
sources=load(OUT/'sources.json');assert len(sources)==3
for s in sources:
 for p,h in s['stored_sha256'].items():assert sha(p)==h
anchors=load(OUT/'anchors.json');assert len(anchors)==8
for a in anchors:
 assert sha(OUT/a['stored'])==a['stored_sha256'] and a['literal'] in load(OUT/a['stored'])['result']
assert all(k in web['E126_open1']['result'] for k in ['Juniperus oxycedrus','Cupressus sempervirens','W. & W. Central Medit.','E. Medit. to Iran'])
assert all(k in web['E126_open2']['result'] for k in ['Juniperus deltoides','SE. Europe to NW. Iran','alternative taxonomy'])
review=load(OUT/'trait_review.json');assert len(review['traits'])==5 and [t['domain'] for t in review['traits']]==reg['trait_domains'];assert not review['independent_expert']
for t in review['traits']:assert t['unblinded'] and sha(t['source_image'])==t['source_sha256'];assert t['depiction'] in ['securely depicted','not securely depicted','ambiguous','not assessable']
d=load(OUT/'decision.json');assert d['prediction_pass'] and d['exact_species_gate_open'] and d['missing_diagnostic_character']=='T5' and review['traits'][-1]['depiction']=='not assessable';assert not any(d[k] for k in ['botanical_identification','independent_assessment','phonetic_mapping','main_holdout_used','Greek_or_Hebrew_language_inference'])
prior=prior_checks();dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),literal_anchors=8,trait_records=5,source_families=3,query_and_access_budget_verified=True,failed_verified_TLS_download_attempts=2,prior_unique_hash_checks=len(prior),verification_scope='Source/record/budget consistency, not independent botanical truth certification',main_holdout_used=False));print(load(OUT/'validation.json'))

