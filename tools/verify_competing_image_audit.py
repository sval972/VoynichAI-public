"""Verify E045 acquisition, display derivations, crop arrays and record consistency."""
import sys,io,math
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,prior_checks
out=ROOT/'results/E045/v1';s=load(out/'selection.json');sv=load(out/'selection_validation.json');assert sv['status']=='pass' and sha('tools/verify_competing_image_selection.py')==sv['verifier_sha256'];freeze=load('data/metadata/E045_case_freeze.json');assert sha(freeze['selection'])==freeze['sha256'];a=load(out/'acquisition.json');assert a['case_freeze_sha256']==sha('data/metadata/E045_case_freeze.json') and a['selection_sha256']==sha(freeze['selection']) and a['script_sha256']==sha('tools/fetch_competing_image_cases.py');assert freeze['frozen_utc']<a['created_utc'];prior=prior_checks()
for p,h in s['hashes'].items():assert sha(p)==h,p
assert len(a['images'])<=12;total=0;seen=set();images={}
for e in a['images']:
 page=e['page'];assert page not in seen;seen.add(page);m=s['mappings'][page];assert m['canvas'] and e['url']==m['canvas']['images'][0]['id'] and e['canvas_id']==m['canvas']['canvas_id'] and e['viewing_envelope']==m['viewing_envelope'];assert len(e['attempts'])<=2;assert freeze['frozen_utc']<e['started_utc']
 if e['status']!='acquired':continue
 p=ROOT/e['path'];assert sha(p)==e['sha256'] and p.stat().st_size==e['bytes']<=30_000_000;total+=e['bytes'];assert sha(e['overview'])==e['overview_sha256']
 with Image.open(p) as im:
  assert list(im.size)==e['dimensions']==[m['canvas']['width'],m['canvas']['height']];cropped=im.crop(e['viewing_envelope']);w=min(1000,cropped.width);size=(w,round(cropped.height*w/cropped.width));assert list(size)==e['overview_size'];buf=io.BytesIO();cropped.resize(size,Image.Resampling.LANCZOS).save(buf,format='JPEG',quality=65);assert buf.getvalue()==(ROOT/e['overview']).read_bytes()
 images[page]=e
assert total==a['total_original_bytes']<=360_000_000;assert seen=={p for p,m in s['mappings'].items() if m['canvas']}
regions=load(out/'regions.json');n=Counter();pixels=0
for r in regions:
 e=images[r['page']];n[r['locus_id']]+=1;assert n[r['locus_id']]<=3;assert r['source']==e['path'] and r['source_sha256']==e['sha256'];assert any(c['event'] and c['event']['locus_id']==r['locus_id'] and c['event']['page']==r['page'] for c in s['cases']);env=e['viewing_envelope'];b=r['overview_request'];sx=(env[2]-env[0])/e['overview_size'][0];sy=(env[3]-env[1])/e['overview_size'][1];rect=[math.floor(env[0]+b[0]*sx),math.floor(env[1]+b[1]*sy),math.ceil(env[0]+b[2]*sx),math.ceil(env[1]+b[3]*sy)];assert rect==r['rectangle'] and env[0]<=rect[0]<rect[2]<=env[2] and env[1]<=rect[1]<rect[3]<=env[3];assert sha(r['path'])==r['sha256'] and sha(r['display'])==r['display_sha256']
 with Image.open(ROOT/e['path']) as original,Image.open(ROOT/r['path']) as crop:
  expected=original.crop(rect);assert list(crop.size)==r['dimensions']==list(expected.size) and crop.mode==expected.mode and crop.tobytes()==expected.tobytes();pixels+=crop.width*crop.height;buf=io.BytesIO();expected.save(buf,format='JPEG',quality=85);assert buf.getvalue()==(ROOT/r['display']).read_bytes()
v=load(out/'visual_review.json');assert v['no_corpus_changes'];rv={x['slot']:x for x in v['cases']};assert set(rv)=={c['slot'] for c in s['cases']};localized=0
for c in s['cases']:
 x=rv[c['slot']];e=c['event'];assert x['locus_id']==e['locus_id'] and x['token']==e['token'] and x['source_role']==e['line_role'];assert x['source_full_locus_agreement']==e['witness_full_locus_agreement']
 if x['candidate_localized']:
  localized+=1;assert c['mapping_status']!='unresolved_mapping' and x['page_localized'] and x['line_localized'];assert x['regions']==[r['path'] for r in regions if r['locus_id']==e['locus_id']];assert x['visible_position']==e['line_role'];assert x['regions']
 else:assert x['status']=='unresolved_mapping' and c['mapping_status']=='unresolved_mapping'
pairs=[rel for rel in ['RM','LM','IIN_M'] if all(rv['P_'+rel+'_'+side]['candidate_localized'] for side in ['A','M'])];partners=sum(rv['A_'+str(i)]['candidate_localized'] for i in [1,2,3]);gate=bool(pairs) and rv['A_M']['candidate_localized'] and partners>=2;assert v['localized_slots']==localized and v['ordinary_pairs_localized']==pairs and v['ambiguous_anchor_and_distinct_partners_localized']==partners and v['operational_coverage_gate']==gate
ex=load('data/metadata/E045_visual_exposure.json');assert ex['selected_pages']==sorted(s['mappings']) and ex['viewed_main_pages']==sorted(images) and ex['overviews_viewed']==len(images) and ex['context_crops_viewed']+ex['detail_crops_viewed']==len(regions);assert not ex['main_holdout_text_computation'] and not ex['split_reassigned'];result=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),selection_validation_sha256=sha(out/'selection_validation.json'),selection_scientific_tests=sv['scientific_tests'],original_images=len(images),original_bytes=total,crops=len(regions),exact_crop_pixels=pixels,localized_slots=localized,coverage_gate=gate,visual_judgments_independently_validated=False,verifier_sha256=sha('tools/verify_competing_image_audit.py'));assert not (out/'validation.json').exists();dump(out/'validation.json',result);print(result)
