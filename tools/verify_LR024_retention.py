from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
meta=load('data/metadata/LR024_retention_manifest.json');reg=load('data/metadata/LR024_scope_registration.json')
assert sha('data/metadata/LR024_scope_registration.json')==meta['scope_registration_sha256'] and sha(reg['scope'])==reg['sha256']
for p,h in meta['hashes'].items():assert sha(p)==h
assert sum(r['queries'] for r in meta['requests'])==meta['search_queries']==reg['search_query_cap']==4
assert sum(r['retrievals'] for r in meta['requests'])==meta['retrievals']==reg['retrieval_cap']==6
assert meta['budget_closed'] and meta['quoted_words']==0 and all(n<=180 for n in meta['derived_prose_word_upper_bounds'].values())
parsed=[json.loads(Path(r['artifact']).read_text(encoding='utf-8')) for r in meta['requests']]
assert len(parsed)==4 and all(parsed)
strings='\n'.join(json.dumps(r,ensure_ascii=False) for r in parsed)
for phrase in ['quick_tour.md','Internal Error','csl01','Shortest-Distance','min']:
    assert phrase in strings,phrase
report=Path('reports/LR024_FINITE_STATE_EVIDENCE_METHODS_REVIEW.md').read_text(encoding='utf-8')
for phrase in ['our inferences','not the entire26-page','linked algorithm papers remain unread','No new model is adopted','## Plain-language explanation','**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**']:
    assert phrase in report,phrase
for link in ['https://github.com/google-research/openfst/blob/main/docs/quick_tour.md','https://cs.nyu.edu/~mohri/pub/csl01.pdf','https://cs.nyu.edu/~mohri/distance.html']:
    assert link in report and link in strings,link
prior=prior_checks();O=Path('results/LR024/v1');O.mkdir(parents=True,exist_ok=True);assert not (O/'validation.json').exists()
dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),ordered_return_checks=4,query_checks=4,retrieval_checks=6,retention_hash_checks=len(meta['hashes']),prior_unique_hash_checks=len(prior),plain_language_complete=True,word_bounds_declared_not_automatically_semantic=True,no_external_replication_or_model_adoption=True))
print(dict(status='PASS',returns=4,queries=4,retrievals=6))
