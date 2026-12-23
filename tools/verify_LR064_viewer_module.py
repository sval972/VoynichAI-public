from pathlib import Path
import sys,re,collections
from urllib.parse import urljoin
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for s in ['data/metadata/LR064_preregistration.json','data/metadata/LR064_output_freeze.json']:verify_bindings(load(s)['bindings'])
check_guard('LR064_HISTORICAL_VIEWER_MODULE');p=load('data/metadata/LR064_preregistration.json');out=Path('results/LR064/v1');r=load(out/'receipt.json');body=Path(r['body_path']).read_bytes();assert sha(r['body_path'])==r['sha256'] and len(body)==r['bytes']<=p['max_bytes'];summary=load(out/'summary.json');assert r==summary['receipt'] and summary['image_requests']==0 and not summary['script_execution']
for i in range(2):
    text=Path(f'literature/raw/LR063/case_{i}_html.body').read_text(encoding='utf8');tags=re.findall(r'<script\b[^>]*>',text);modules=[tag for tag in tags if re.search(r'type\s*=\s*[\"\']module[\"\']',tag)];routes=[urljoin('https://digital.bodleian.ox.ac.uk/',re.search(r'src\s*=\s*[\"\']([^\"\']+)',tag).group(1)) for tag in modules];assert routes==[p['url']]==summary['old_html_module_routes'][i]
counts={};snippets=[]
if r['status']=='COMPLETE':
    text=body.decode('utf8');matches=[]
    for term in p['terms']:
        found=list(re.finditer(re.escape(term),text,re.IGNORECASE));counts[term]=len(found);matches += [(m.start(),term) for m in found]
    for start,term in sorted(matches)[:p['max_snippets']]:
        a=max(0,start-80);b=min(len(text),a+p['snippet_characters']);snippets.append(dict(term=term,match_offset=start,span=[a,b],text=text[a:b]))
dump(out/'source_snippets.json',dict(whole_source_complete=r['status']=='COMPLETE',counts=counts,max_snippets=24,snippets=snippets,no_absence_inference_from_snippet_truncation=True));dump(out/'independent_source_audit.json',dict(status='pass_preserved_module_receipt',P1=r['status']=='COMPLETE',bytes=len(body),source_routes=2,shared_standard_URL_resolution=True,no_runner_or_application_import=True,no_script_execution_or_pixels=True));print(dict(status=r['status'],bytes=len(body),term_counts=counts,snippets=len(snippets)))
