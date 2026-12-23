from pathlib import Path
from datetime import datetime,timezone
import sys
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
OUT=Path('results/E124/v1');reg=load('data/metadata/E124_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['inputs'].items():assert sha(p)==h
acq=load(OUT/'acquisition.json');assert sha('tools/fetch_anchor_images.py')==acq['fetcher_sha256'];assert len(acq['images'])==2;roles=load('data/metadata/folio_split.json')
for r,s in zip(acq['images'],reg['selected']):
 assert r['outcome']=='saved' and r['page']==s['page'] and r['canvas_id']==s['canvas']['canvas_id'] and r['url']==s['canvas']['images'][0]['id'];assert r['split']==roles[r['page'][:-1]]['split']=='train';assert sha(r['path'])==r['sha256'] and Path(r['path']).stat().st_size==r['bytes']<=reg['bounds']['per_image_bytes'];assert reg['frozen_utc']<r['started_utc'];im=Image.open(r['path']);assert list(im.size)==r['dimensions']==[s['canvas']['width'],s['canvas']['height']];assert sha(r['preview'])==r['preview_sha256'];expected=im.resize((1000,round(im.height*1000/im.width)),Image.Resampling.LANCZOS);actual=Image.open(r['preview']);assert actual.mode==expected.mode and actual.size==expected.size and actual.tobytes()==expected.tobytes()
choices=load(OUT/'crop_choices.json');crops=load(OUT/'crops.json');assert len(crops)==3<=reg['bounds']['crops'];assert choices['chosen_utc']>reg['frozen_utc']
for c,choice in zip(crops,choices['choices']):
 assert all(c[k]==choice[k] for k in choice);assert choices['chosen_utc']<=c['created_utc'];assert sha(c['path'])==c['sha256'] and sha(c['source'])==c['source_sha256'];expected=Image.open(c['source']).crop(c['box']);actual=Image.open(c['path']);assert actual.mode==expected.mode and actual.size==expected.size and actual.tobytes()==expected.tobytes()
review=load(OUT/'visual_review.json');assert review['whole_pages_reviewed']==['f15v','f16r'] and set(review['crops_reviewed'])=={r['id'] for r in crops};assert review['primed'] and not review['independent_palaeography'] and not review['botanical_assessment_performed'];assert {r['target'] for r in review['observations']}=={r['target'] for r in crops}
d=load(OUT/'decision.json');assert d['prediction_pass'] and d['fixed_target_regions_localized']==3;assert not any(d[k] for k in ['complete_diplomatic_reading_certified','independent_palaeography','botanical_identification','final_r_m_equivalence','phonetic_mapping','main_holdout_used'])
prior=prior_checks();dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),source_images=2,preview_pixel_replays=2,crop_pixel_replays=3,target_documentary_judgments=3,prior_unique_hash_checks=len(prior),verification_scope='Acquisition, image identity, recorded primed observations; not independent palaeographic/botanical certification',main_holdout_used=False));print(load(OUT/'validation.json'))

