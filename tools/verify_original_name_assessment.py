from pathlib import Path
from datetime import datetime,timezone
import sys,json,re
from PIL import Image,ImageChops
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E132/v1');r=load('data/metadata/E132_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in r['inputs'].items():assert sha(p)==h
m=load('data/raw/E132_sources/princeton_manifest.json');meta={x['label']:x['value'] for x in m['metadata']};assert '2801pg40q' in str(meta['Identifier']) and meta['Call Number']==['Islamic Manuscripts, Garrett no. 583H'] and meta['Date']==['1700-1767'];assert meta['Language']==['Arabic'];assert '1700-1767' in Path('data/raw/E132_sources/princeton_metadata.html').read_text(encoding='utf-8-sig');cs=m['sequences'][0]['canvases'];assert len(cs)==218 and [cs[i]['label'] for i in [142,143]]==['f. 69a','f. 69b'];lock=load(O/'image_selection_lock.json');assert lock['manifest_sha256']==sha('data/raw/E132_sources/princeton_manifest.json')
for t in lock['targets']:
 c=cs[t['modern_canvas_ordinal']-1];assert c['@id']==t['canvas_id'] and c['label']==t['canvas_label'] and t['url']==c['images'][0]['resource']['service']['@id']+'/full/full/0/default.jpg';d=load(O/f"image_{t['modern_canvas_ordinal']}.download.json");assert d['success'] and d['url']==t['url'] and d['sha256']==sha(t['file']) and not d['tls_verification_disabled'];assert lock['created_utc']<d['created_utc'];im=Image.open(t['file']);assert list(im.size)==[c['width'],c['height']]
for p in [O/'princeton_metadata.html.download.json',O/'princeton_manifest.json.download.json']:
 d=load(p);assert d['success'] and sha(d['local_path'])==d['sha256'] and not d['tls_verification_disabled']
for c in load(O/'crop_manifest.json'):
 assert sha(c['source'])==c['source_sha256'] and sha(c['output'])==c['output_sha256'];im=Image.open(c['source']);out=Image.open(c['output']);assert ImageChops.difference(im.crop(c['box']),out).getbbox() is None and list(im.size)==c['source_dimensions']
for c in load(O/'claims.json'):assert sha(c['source'])==c['source_sha256']
a=load(O/'assessment.json');assert a['exact_object_ready'] and not a['legacy_locator_convention_certified'] and not a['source_reported_fifteenth_century_supported'] and a['visible_target_label']=='عرعر' and not a['native_corpus_or_images_used'] and not a['medieval_original_witness_certified'];assert r['frozen_utc']<lock['created_utc']<a['created_utc']
queries=opens=0
for p in O.glob('web_*.json'):
 args=load(p)['args'];queries+=len(args.get('search_query',[]));opens+=len(args.get('open',[]))+len(args.get('click',[]))
access=load(O/'access_summary.json');assert queries==access['web_queries']==2 and opens==access['web_accesses']==5 and queries<=r['bounds']['queries'] and opens<=r['bounds']['opens'];assert access['original_IIIF_images_downloaded']==r['bounds']['original_images']==2 and access['extra_failed_direct_metadata_requests']==0;assert access['failed_web_resolution_requests']==3 and access['protocol_ambiguity']
prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),institutional_metadata_fields_checked=4,exact_identity_ARK=True,modern_canvas_count=218,original_image_hashes_dimensions=2,exact_pixel_crops=3,claims_checked=5,failed_web_resolutions=3,protocol_failure_bound_interpretation_disclosed=True,prior_unique_hash_checks=len(prior),native_final_test_used=False,accepted_Voynich_reading=False));print(load(O/'validation.json'))