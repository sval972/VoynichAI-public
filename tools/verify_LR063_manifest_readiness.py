from pathlib import Path
import sys,html,re,json
from urllib.parse import urljoin,urlsplit
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/LR063_preregistration.json','data/metadata/LR063_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('LR063_HISTORICAL_MANIFEST_READINESS');p=load('data/metadata/LR063_preregistration.json');out=Path('results/LR063/v1');summary=load(out/'summary.json');assert len(summary['records'])==2 and summary['source_pixels_viewed']==summary['image_requests']==0;http=0;ready=0;leaves=0;statuses=[]
def receipt(r,cap):
    global http
    body=Path(r['body_path']).read_bytes();assert sha(r['body_path'])==r['sha256'] and len(body)==r['bytes']<=cap==r['cap_bytes'];http+=1;return body
for i,(source,record) in enumerate(zip(p['sources'],summary['records'])):
    assert record['source']==source;h=record['html_receipt'];assert h==load(out/f'case_{i}_html_receipt.json') and h['url']==source['url'];body=receipt(h,2*1024**2)
    if h['status']=='COMPLETE':
        assert h['http_status']==200;decoded=html.unescape(body.decode('utf8')).replace('\\/','/');decoded=re.sub(r'\\u00([0-9a-fA-F]{2})',lambda m:chr(int(m.group(1),16)),decoded);route=record['route'];matches=[]
        # Shared declarative URI grammar, independent receipt/span reconstruction.
        for match in re.finditer(r'''(?:https?://|/)[^\s<>"'`\\]+''',decoded):
            token=match.group();url=urljoin(h['final_url'],token);parts=urlsplit(url)
            if parts.scheme=='https' and not parts.username and not parts.password and parts.port in [None,443] and (parts.hostname=='bodleian.ox.ac.uk' or (parts.hostname or '').endswith('.bodleian.ox.ac.uk')) and 'manifest' in parts.path.lower() and parts.path.lower().endswith('.json'):matches.append(dict(decoded_span=list(match.span()),literal=token,url=url))
        urls=sorted(set(r['url'] for r in matches));assert route['matches']==matches and route['distinct_urls']==urls and route['status']==('UNIQUE' if len(urls)==1 else 'ABSENT' if not urls else 'AMBIGUOUS')
        if len(urls)!=1:assert record['manifest_receipt'] is None
        else:
            mr=record['manifest_receipt'];assert mr==load(out/f'case_{i}_manifest_receipt.json') and mr['url']==urls[0];mb=receipt(mr,4*1024**2)
            if mr['status']=='COMPLETE':
                manifest=json.loads(mb);s=record['manifest_summary']
                if s:
                    ready+=1;assert s['id']==manifest.get('id',manifest.get('@id')) and s['context']==manifest.get('@context') and s['label']==manifest.get('label') and s['rights']==manifest.get('rights',manifest.get('license'));labels=s['canvas_labels'];canvases=[]
                    for r in labels:
                        c=manifest
                        for component in r['path']:c=c[component]
                        assert r['id']==c.get('id',c.get('@id')) and r['label']==c.get('label');canvases.append(dict(path=r['path'],canvas=c))
                    expected_count=sum(len(s.get('canvases',[])) for s in manifest['sequences']) if 'sequences' in manifest else sum(c.get('type')=='Canvas' for c in manifest.get('items',[]));assert len(labels)==s['canvas_count']==expected_count
                    def flatten(v):
                        if isinstance(v,str):return [v]
                        if isinstance(v,list):return sum((flatten(x) for x in v),[])
                        if isinstance(v,dict):return sum((flatten(x) for x in v.values()),[])
                        return []
                    pattern=r'(?:f(?:ol(?:io)?)?\.?\s*)?0*'+str(source['target_folio'])+r'\s*r(?:ecto)?';expected=[c for c in canvases if any(re.fullmatch(pattern,label.strip().lower()) for label in flatten(c['canvas'].get('label')))];leaf=record['leaf_candidate'];assert leaf['matches']==expected and leaf['status']==('UNIQUE_LABEL_CANDIDATE' if len(expected)==1 else 'ABSENT' if not expected else 'AMBIGUOUS') and not leaf['primary_text_confirmed'] and leaf['no_source_pixels_viewed'];leaves+=int(len(expected)==1)
                else:assert record.get('manifest_parse_error')
    else:assert record['route'] is None and record['manifest_receipt'] is None
    statuses.append(dict(source=i,html_status=h['status'],route_status=record['route']['status'] if record['route'] else 'NOT_EVALUATED',manifest_status=record['manifest_receipt']['status'] if record['manifest_receipt'] else 'NOT_REQUESTED',candidate_status=record['leaf_candidate']['status'] if record['leaf_candidate'] else 'NOT_EVALUATED'))
assert 'Ran 9 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8') and http<=4;dump(out/'independent_route_audit.json',dict(status='pass_bounded_source_readiness',P1=True,P2=ready==2,P3=leaves==2,requests=http,complete_manifests=ready,unique_label_candidates=leaves,source_statuses=statuses,source_pixels_viewed=0,shared_declarative_URI_and_label_grammar=True,no_extractor_import=True,no_shape_or_language_claim=True));print(dict(requests=http,manifests=ready,leaf_candidates=leaves,statuses=statuses))
