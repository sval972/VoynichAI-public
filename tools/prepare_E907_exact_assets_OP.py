"""Next design/history only; no asset request or content parse."""
from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
a=read('results/E906/v1/independent_audit.json');assert a['prediction_pass']is False
m=a['metadata'];pdf=m['PDF_descriptors'];scans=m['scandata_descriptors']
assert len(pdf)==len(scans)==1 and m['selected_original_PDF']is None
records=[]
for role,d in [('derivative_PDF',pdf[0]),('original_scandata_XML',scans[0])]:
 f={k:d['fields'][k]['value']for k in ['name','source','format','size','md5','sha1']}
 url='https://archive.org/download/'+m['identifier']+'/'+f['name']
 out='data/metadata/E907_'+role+'_source_history.json'
 p=subprocess.run([sys.executable,'-B','-X','utf8',str(local('tools/lookup_source_history.py')),
  '--url',url,'--output',out],cwd=R,capture_output=True,timeout=30)
 assert p.returncode==0
 records.append(dict(role=role,source_index=d['index'],URL=url,descriptor=f,
  source_history=out,source_history_SHA256=sha(out),history_status=read(out)['status']))
p=subprocess.run(['rg','-l','--glob','*.md','americanmedicina00mill','reports','experiments'],cwd=R,capture_output=True,text=True,timeout=15)
assert p.returncode in [0,1]
hits=p.stdout.splitlines();assert len(hits)<=30
write('data/metadata/E907_exact_asset_preparation.json',dict(utc=now(),registered=False,executed=False,
 original_final='results/E906/v1/independent_audit.json',original_final_SHA256=sha('results/E906/v1/independent_audit.json'),
 origin_seal='results/E906/report_artifact_manifest.json',origin_seal_SHA256=sha('results/E906/report_artifact_manifest.json'),
 canonical_route_precedent='tools/LR160_contract.py',route_precedent_SHA256=sha('tools/LR160_contract.py'),
 old_API_source_not_requested_or_reread=True,records=records,
 bounded_literal_identifier_MD_candidates=hits,
 manual_review='E905 report and E906 report/protocol/draft identify this item; no earlier exact-item report found by bounded literal Markdown search. Index misses do not prove first use, pristine bytes, copying or model independence.',
 prior_exposure='E905 catalogue and E906 item metadata/one complete authored projection; no PDF/XML/image bytes.',
 closed_scopes='E905query/E906original-PDF-selection stayclosed. E906original-PDF prediction False; derivative lineage never relabeled.',
 no_asset_request_body_render_model_or_native=True))
print('E907 exact known derivative/XML URL histories prepared; no asset access.')
