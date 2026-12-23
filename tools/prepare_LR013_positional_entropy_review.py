from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
names=[('LR013_search1',31695),('LR013_access2',35057),('LR013_access3',641)];ret=[]
for name,n in names:
 chunks=sorted(Path('data/metadata').glob(name+'_chunk*.json'));s=''.join(load(p) for p in chunks);assert len(s)==n;p=Path('data/metadata')/(name+'.json');assert not p.exists();dump(p,s);ret.append(dict(path=p.as_posix(),characters=n,sha256=sha(p),chunks={z.as_posix():sha(z) for z in chunks}))
O=Path('results/LR013/v1');O.mkdir(parents=True);source='data/metadata/LR013_search1.json';s=load(source)
phrases=['# The Voynich Manuscript’s positional entropy collapse: comparative evidence from languages and ciphers','Rod Kinnison','Published online: 07 Sep 2026','10.1080/01611194.2026.2697318','bigram and trigram bits per character','positional cross-entropy within words','strict recto–verso train–test separation','transcription-layer isolation','collapse of medial positional entropy','verbose substitution cipher derived from a Latin source text','internal adjacency is randomized']
anchors=[]
for x in phrases:
 i=s.find(x);assert i>=0,x;anchors.append(dict(phrase=x,source=source,source_sha256=sha(source),start=i,end=i+len(x)))
dump(O/'method_anchors.json',anchors);dump(Path('data/metadata/LR013_source_retention.json'),dict(created_utc=datetime.now(timezone.utc).isoformat(),retained=ret,total_characters=67393,queries_used=4,opens_used=4,cached_finds_used=0,publisher_abstract_only=True,full_methods_code_data_unexamined=True,no_HTTP_status_inferred=True,irrelevant_nonprimary_search_results_retained_but_excluded=True,query_domain_policy='first2domain-restricted; last2exactDOI/author queries; primary publisher only adopted'))
dump(Path('data/metadata/LR013_documentary_exposure.json'),dict(created_utc=datetime.now(timezone.utc).isoformat(),role='DOCUMENTARY_PUBLIC_DISCOVERY',primary_scope='publisher abstract/metadata, no numerical tables/folio-specific examples',no_new_native_text_or_closedfile=True,excluded_from=['native feature design','key selection','fresh confirmation','new native statistical aggregates'],unrelated_search_results_not_source_evidence=True))
dump(O/'identity_and_scope.json',dict(author='Rod Kinnison',title='The Voynich Manuscript’s positional entropy collapse: comparative evidence from languages and ciphers',date='2026-09-07',DOI='10.1080/01611194.2026.2697318',primary='https://www.tandfonline.com/doi/abs/10.1080/01611194.2026.2697318',source_scope='indexed publisher abstract only',full_article_PDF_CrossrefAPI_unavailable=True,empirical_numbers_estimators_comparators_preprocessing_splits_data_code_unexamined=True,no_reproduction_or_language_key_inference=True))
print(dict(status='retained',characters=67393,anchors=11))