from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E131/v1');r=load('data/metadata/E131_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in r['inputs'].items():assert sha(p)==h
l=load(O/'rule_ledger.json');assert r['frozen_utc']<l['created_utc'];assert len(l['entries'])==l['claimed_entries']==14 and len({e['EVA_key'] for e in l['entries'] if e['EVA_key']})==13;assert sum(e['EVA_key'] is None for e in l['entries'])==l['unresolved_columns']==1
for e in l['entries']:assert sha(e['source'])==e['source_sha256'] and e['page'] in [56,57]
for a in l['source_anchors']:assert a['marker'] in load(a['file'])['result']
assert not l['accepted_sound_mapping'] and not l['arbitrary_token_decoder_ready'] and not l['original_pdf_downloaded'] and not l['glyph_pixels_viewed'];assert len(l['gates'])==6 and not any(g['ready'] for g in l['gates'])
files=sorted(O.glob('web_*.json'));assert len(files)==4;queries=opens=shots=0
for p in files:
 a=load(p)['args'];queries+=len(a.get('search_query',[]));opens+=len(a.get('open',[]));shots+=len(a.get('screenshot',[]))
a=load(O/'access_summary.json');assert (queries,opens,shots)==(2,6,2);assert queries<=r['bounds']['web_queries'] and opens+shots<=r['bounds']['opens'];downloads=sorted(O.glob('download_*.json'));assert len(downloads)==a['direct_download_attempts']==2
for p in downloads:
 d=load(p);assert not d['success'] and d['bytes']==0 and d['local_path'] is None and not d['tls_verification_disabled']
assert not list(Path('data/raw/E131_sources').iterdir());assert not load('data/metadata/E131_public_exposure.json')['native_corpus_parsed'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),proposed_table_entries=14,text_identifiable_keys=13,unresolved_table_columns=1,source_anchor_checks=len(l['source_anchors']),closed_readiness_gates=6,queries=queries,source_accesses_including_screenshots=opens+shots,failed_direct_attempts=2,prior_unique_hash_checks=len(prior),native_corpus_parsed=False,native_final_test_used=False,arbitrary_token_decoder_ready=False));print(load(O/'validation.json'))