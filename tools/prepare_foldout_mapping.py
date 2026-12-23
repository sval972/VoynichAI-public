import re,sys
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,prior_checks
from src.corpus.foldout_mapping import surface_groups,validate_box,canvas_by_id
out=ROOT/'results/E034/v1';assert not out.exists();reg=load('data/metadata/E034_preregistration.json');assert sha(reg['protocol'])==reg['sha256'];assert sha(reg['prior_seal'])==reg['prior_seal_sha256'];priors=prior_checks()
for e in load('data/metadata/E034_document_sources.json'):assert sha(e['path'])==e['sha256']
cs=load('data/metadata/yale_canvases.json')['canvases'];split=load('data/metadata/folio_split.json');old={c['slot']:c for c in load('results/E033/v1/selection.json')['cases']};rows=[]
specs=[('D3','f85r1','1006228','q14',['f85r1'],[500,150,2600,3600],'whole scan main page, with prespecified protected viewing envelope'),('P2','f86v5','1006230','q14',['f86v5','f86v3'],[0,0,4897,3788],'left panel of two'),('D4','f102r1','1006251','q19',['f101v1','f102r1','f102r2'],[0,0,8176,3864],'middle panel of three')]
for slot,page,oid,doc,surfaces,envelope,position in specs:
 text=(ROOT/f'data/raw/E034_sources/{doc}.html').read_text(encoding='utf-8');start=text.index('ID="'+page+'"');match=re.search(r'child_oid=(\d+)',text[start:]);assert match and match[1]==oid
 anchor=text[start:start+match.end()+240];canvas=canvas_by_id(cs,oid);validate_box(envelope,[0,0,canvas['width'],canvas['height']]);groups=surface_groups(surfaces,split)
 assert old[slot]['event']['page']==page
 rows.append(dict(slot=slot,page=page,case_event_id=old[slot]['event_id'],locus_id=old[slot]['event']['locus_id'],token=old[slot]['event']['token'],source_document=f'data/raw/E034_sources/{doc}.html',source_sha256=sha(f'data/raw/E034_sources/{doc}.html'),source_anchor=anchor,source_anchor_offset=start,canvas=canvas,documented_position=position,documented_surfaces=groups,viewing_envelope=envelope,prior_case=old[slot]))
inputs=[reg['protocol'],'data/metadata/E034_preregistration.json','data/metadata/E034_document_sources.json','data/metadata/yale_canvases.json','data/metadata/folio_split.json','data/raw/documentation/IVTFF_format.pdf','results/E033/v1/selection.json','src/corpus/foldout_mapping.py','tests/test_foldout_mapping.py','tools/prepare_foldout_mapping.py']
out.mkdir(parents=True);dump(out/'mapping.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(priors),hashes={p:sha(p) for p in inputs},mappings=rows,new_target_pixels_viewed=False))
dump(ROOT/'data/metadata/E034_mapping_freeze.json',dict(frozen_utc=datetime.now(timezone.utc).isoformat(),path='results/E034/v1/mapping.json',sha256=sha(out/'mapping.json'),new_target_pixels_viewed=False))
print('Frozen mappings',[(r['slot'],r['canvas']['canvas_id'],r['documented_surfaces']) for r in rows])
