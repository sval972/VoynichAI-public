import sys,re,json
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,prior_checks
out=ROOT/'results/E043/v1';prior=prior_checks();r=load(out/'results.json');reg=load('data/metadata/E043_preregistration.json');assert sha(reg['protocol'])==reg['sha256']==r['protocol_sha256'];assert sha(reg['prior_seal'])==reg['prior_seal_sha256'];assert reg['frozen_utc']<r['created_utc']
for p,h in r['hashes'].items():assert sha(p)==h
claims=load(out/'claim_evidence.json');assert len(claims)==r['claims']==12
for c in claims:
 assert sha(c['path'])==c['sha256'];d=load(c['path'])
 for k in c['selector']:d=d[k]
 assert d==c['value']
sources=load(out/'source_review.json');assert len(sources)==3 and not sources[0]['technical_claims_from_full_paper'];assert not r['full_Timm_paper_access'] and not r['novelty_established']
for s in sources:
 if 'path' in s:assert sha(s['path'])==s['sha256']
pages=load('data/raw/E043_sources/review_pages.json');sections={s['id']:s['text'] for s in load('data/raw/E043_sources/units_sections.json')};anchors=0
for a in sources[1]['anchors']:
 text=' '.join(pages[a['page']-1].split())
 for term in a['terms']:assert term in text;anchors+=1
for a in sources[2]['anchors']:
 for term in a['terms']:assert term in sections[a['section']];anchors+=1
acq=load('data/metadata/E043_acquisition.json');assert len(acq['queries'])<=6;assert len(acq['web_opens'])+len(acq['local_http_payloads'])<=6;assert len(acq['source_families'])==3
ex=load('data/metadata/E043_public_exposure.json');assert ex['viewed_pages']==[17,18] and ex['read_pages']==[16,17,18];assert not ex['new_manuscript_scans_viewed'] and not ex['main_holdouts_pristine_claim']
assert r['fixed_relation_candidates']==[['r','m'],['l','m'],['iin','m'],['iin','im'],['iiin','im'],['y','g']]
for name in ['reports/E043_EVIDENCE_AND_DISCRIMINATOR_REVIEW.md','papers/E043_TERMINAL_METHODS_OUTLINE.md']:
 s=(ROOT/name).read_text(encoding='utf-8');assert '## Plain-language explanation' in s
v=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),exact_numerical_selectors=len(claims),documentary_anchors=anchors,source_families=3,full_Timm_paper_access=False,new_native_statistics=0,scientific_test_suite_claimed=False,historical_and_novelty_judgments_formally_verified=False,verifier_sha256=sha('tools/verify_evidence_review_E043.py'));assert not (out/'validation.json').exists();dump(out/'validation.json',v);print(v)
