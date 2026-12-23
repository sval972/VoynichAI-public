from pathlib import Path
import sys,re
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E434_preregistration.json');f=load('data/metadata/E434_completed_outputs_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);o=Path('results/E434/v1');assert not (o/'independent_static_audit.json').exists();rows=load(o/'receipts.json');s=load(o/'producer_summary.json');assert len(rows)==s['requests']<=3;total=0
for index,r in enumerate(rows):
    path=Path(r['raw_path']) if r['status']=='pass' else Path(r['partial_path']);data=path.read_bytes() if path.exists() else b'';assert len(data)==r['bytes'];total+=len(data);assert r['bytes']<=p['maximum_bytes_each']+4096 and r['redirects']<=2
    if r['status']=='pass':assert sha(path)==r['sha256'] and r['HTTP_status']==200
    else:assert 'error' in r and r['partial_sha256']==(sha(path) if path.exists() else None)
assert total==s['total_received_bytes'];full=s['status']=='pass';guard=load('logs/storage_resume_2026_10_03/E434_STATIC_VIEWER_guard.json');assert not guard['storage_events'] and not guard['stop_reason'];assert (guard['worker_returncode']==0)==full;stderr=(o/'fixtures.stderr.txt').read_text(encoding='utf8');assert 'Ran 6 tests' in stderr and '\nOK\n' in stderr
if full:
    assert total<=p['maximum_total_bytes'];plan=load(o/'resource_plan.json');assert rows[0]['url']==p['source_url'] and plan['HTML_sha256']==rows[0]['sha256'];html=Path(rows[0]['raw_path']).read_text(encoding='utf8');tags=[];imgs=[];chunks=[]
    class Parse(HTMLParser):
        depth=0
        def handle_starttag(self,tag,attrs):
            a=dict(attrs)
            if tag=='script':
                self.depth+=1
                if a.get('src'):tags.append(a['src'])
            if tag=='img' and a.get('src'):imgs.append(dict(src=a['src'],width=a.get('width'),height=a.get('height')))
        def handle_endtag(self,tag):
            if tag=='script':self.depth=max(0,self.depth-1)
        def handle_data(self,data):
            if self.depth:chunks.append(data)
    parser=Parse();parser.feed(html);eligible=[];rejected=[]
    for ref in tags:
        url=urljoin(p['source_url'],ref);u=urlsplit(url)
        if u.scheme=='https' and u.netloc=='voynich-sh.netlify.app' and u.path.endswith('.js') and not u.fragment and url not in eligible:eligible.append(url)
        else:rejected.append(url)
    assert plan['references']==dict(selected=eligible[:2],additional_eligible_not_requested=eligible[2:],rejected=rejected,HTML_image_references=imgs,inline_script_chunks=len(chunks));assert len(rows)==1+len(eligible[:2]) and [r['url'] for r in rows[1:]]==eligible[:2]
    def image_candidates(source):
        fragments=re.split('[\"\'\r\n]',source);out=set()
        # Production candidates start/end at quote boundaries; independently rescan the delimiting characters.
        for match in re.finditer(r'''["']([^"'\r\n]+)["']''',source):
            fragment=match.group(1)
            if re.search(r'\.(jpg|jpeg|png|webp)([?#].*)?$',fragment,re.I) or fragment.startswith('https://') and ('iiif' in fragment.lower() or 'collections.library.yale.edu' in fragment):out.add(fragment)
        return sorted(out)
    # Quote extraction shares the declared regex convention, not a JavaScript semantic parser.
    literals=image_candidates(html);assert plan['HTML_literal_image_references']==literals;meta=load(o/'image_reference_metadata.json');assert meta['HTML_image_refs']==imgs and meta['HTML_literal_image_refs']==literals;expected=[dict(url=r['url'],image_literals=image_candidates(Path(r['raw_path']).read_text(encoding='utf8'))) for r in rows[1:]];assert meta['script_literals']==expected and meta['original_scan_checksum_crop_binding']=='UNKNOWN'
verify_bindings(f['bindings']);dump(o/'independent_static_audit.json',dict(status='pass' if full else 'pass_preserved_incomplete_static_request',R1='PASS',R2='PASS_SCOPED_STATIC_RESOURCE_BINDINGS' if full else 'INCOMPLETE',R3='UNKNOWN_ORIGINAL_SCAN_CROP_BINDING',R4='PASS_DECLARED_STATIC_ONLY_SCOPE',requests=len(rows),total_received_bytes=total,HTML_tag_parser_independently_reconstructed=True,quoted_fragment_regex_shared_not_JS_semantics=True,no_browser_image_dataset_API_or_code_execution=True));print(load(o/'independent_static_audit.json'))
