"""Apply the pre-pixel metadata selection, without fetching or viewing thumbnails."""
from pathlib import Path
from datetime import datetime, timezone
import re, sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load, dump, sha
from tools.research_checkpoint_helpers import registration_commit

amend = load('data/metadata/LR033_two_document_amendment_v2.json')
for p,h in amend['bindings'].items(): assert sha(p)==h,p
out = Path('data/metadata/LR033_page_selection_v1.json'); assert not out.exists()
selected=[]; bindings=['data/metadata/LR033_two_document_amendment_v2.json']
for index in (1,2):
    receipt='literature/raw/LR033/ordinary_request'+str(index)+'.json'
    r=load(receipt); assert r['successful_manifest_candidate'] and sha(r['path'])==r['sha256']
    m=load(r['path']); canvases=m['sequences'][0]['canvases']
    candidates=[c for c in canvases if isinstance(c.get('label'),str) and re.fullmatch(r'1r(?:\s*\(\d+\))?',c['label'])]
    reason='first explicit folio 1 recto label'
    if not candidates:
        candidates=[c for c in canvases if isinstance(c.get('label'),str) and re.fullmatch(r'1(?:\s*\(\d+\))?',c['label'])]
        reason='first explicit page 1 label'
    bindings.extend([receipt,r['path']])
    if not candidates: continue
    c=candidates[0]; assert len(c['images'])==1
    resource=c['images'][0]['resource']; url=resource['@id']
    assert url.startswith('https://api.digitale-sammlungen.de/iiif/image/v2/') and url.endswith('/full/full/0/default.jpg') and resource['format']=='image/jpeg'
    selected.append(dict(identifier=r['identifier'],manifest_path=r['path'],manifest_sha256=r['sha256'],canvas_id=c['@id'],canvas_label=c['label'],image_url=url,expected_width=c['width'],expected_height=c['height'],license=m.get('license'),reason=reason,no_pixel_based_selection=True,no_cross_document_alignment_assumed=True,target_path='literature/raw/LR033/'+r['identifier']+'_folio1r.jpg'))
assert len(selected)<=amend['max_selected_images']
dump(out,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_pixels=True,bindings={p:sha(p) for p in bindings},selected=selected,unchanged_selection_no_replacements=True))
registration_commit('LR033_page_selection_v1',bindings+[out.as_posix(),'tools/freeze_LR033_page_selection.py'],'Freeze one metadata-selected complete page per historical-cipher source before pixels')
print([(r['identifier'],r['canvas_label']) for r in selected])
