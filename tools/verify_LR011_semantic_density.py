from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
R=Path('results/LR011/v1');R.mkdir(parents=True,exist_ok=False);r=load('data/metadata/LR011_preregistration.json')
assert sha(r['protocol'])==r['sha256']
for p,h in r['inputs'].items():assert sha(p)==h
for eid in ('LR009','LR010'):
 for p,h in load(f'results/{eid}/report_artifact_manifest.json')['hashes'].items():assert sha(p)==h
sources={};chunks={}
for name,length in [('LR011_search1',25375),('LR011_access2',32121),('LR011_access3',607)]:
 ps=sorted(Path('data/metadata').glob(name+'_chunk*.json'));s=''.join(json.loads(p.read_text(encoding='utf-8-sig')) for p in ps);assert len(s)==length
 p=Path('data/metadata')/(name+'.json');assert not p.exists();dump(p,s);assert load(p)==s;sources[name]=s;chunks[name]={x.as_posix():sha(x) for x in ps}
s=sources['LR011_search1'];doi='10.1080/01611194.2026.2716121';url='https://www.tandfonline.com/doi/full/'+doi
assert url in s and 'Domingo Delgado' in s and 'Published online: 07 Sep 2026' in s and 'Letter to the Editor' in s
anchors=[]
for key,fragment,source in [('identity_DOI',doi,'LR011_search1'),('author','Domingo Delgado','LR011_search1'),('publication_date','Published online: 07 Sep 2026','LR011_search1'),('article_type','Letter to the Editor','LR011_search1'),('access_link','needAccess=true','LR011_search1'),('Greshko_limit_section','4.4. Low information density','LR011_access2'),('Greshko_label_limit','only two letters at most','LR011_access2'),('Greshko_expected_range','57,000–76,000 plaintext letters','LR011_access2'),('Greshko_density_caution','premature to dismiss a verbose cipher','LR011_access2')]:
 ss=sources[source];i=ss.index(fragment);anchors.append(dict(key=key,tool_result=source,tool_string_start=i,tool_string_end=i+len(fragment),fragment_sha256=hashlib.sha256(fragment.encode()).hexdigest()))
assert 'not accessible via this tool' in sources['LR011_access3'] and 'Internal Error' in sources['LR011_access2']
dump(R/'identity_and_scope.json',dict(title='Technical rebuttal: semantic density and the “Naibbe” verbosity constraint',author='Domingo Delgado',DOI=doi,publication_date='2026-09-07',type='Letter to the Editor',publisher_url=url,pages_as_indexed='1–2',argument_body_examined=False,abstract_present_in_examined_target_passages=False,numerical_premises_or_conclusion_unverified=True,metadata_only_for_rebuttal=True,original_Greshko4_4_partial_indexed_limitation_examined=True,main_PDF_and_workbook_unexamined=True,no_http_status_inferred_from_generic_tool_error=True))
dump(R/'method_anchors.json',anchors)
dump(Path('data/metadata/LR011_source_retention.json'),dict(created_utc=datetime.now(timezone.utc).isoformat(),tool_response_hashes={name:sha('data/metadata/'+name+'.json') for name in sources},chunks=chunks,requests=dict(primary_searches=4,opens=4,cached_finds=0),target_body_unavailable=True,no_paywall_bypass_or_shellHTTP=True,primary_related_section_partial_only=True,unrelated_incidental_search_results_not_analyzed=True))
dump(Path('data/metadata/LR011_documentary_exposure.json'),dict(created_utc=datetime.now(timezone.utc).isoformat(),role='DOCUMENTARY_PUBLIC_DISCOVERY',new_native_computation_or_closedfile=False,author_native_aggregate_estimates_in_prose_only=True,source_illustration_label_limitation_read_as_documentary_only=True,examples_excluded_from_feature_design_key_selection_and_fresh_confirmation=True,incidental_new_paper_titles=['Voynich positional entropy collapse','DescryptTool agentic workbench','Voynich dynamic-text analysis'],those_papers_unreviewed_and_not_evidence=True))
prior=prior_checks();dump(R/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),retained_tool_characters=sum(map(len,sources.values())),retained_tool_results=3,chunks=sum(map(len,chunks.values())),anchors=9,primary_identity_verified=True,rebuttal_body_unexamined=True,prior_unique_hash_checks=len(prior)))
print(dict(status='pass',metadata_only=True,anchors=9))
