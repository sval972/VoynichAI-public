from pathlib import Path
import sys,json,math,hashlib
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E593_preregistration.json','data/metadata/E593_output_freeze.json']:verify_bindings(load(p)['bindings'])
for tag in ['E593_FIXED_IMAGE_SERVICE_METADATA','E593_DELIVERED_FRAME_PREPARATION']:check_guard(tag)
p=load('data/metadata/E593_preregistration.json');out=Path('results/E593/v1');services=load(out/'service_summary.json');delivery=load(out/'delivery_summary.json');views=[]
for source,r,d in zip(p['sources'],services['rows'],delivery['rows']):
    assert r['source']==source;payload=Path(r['path']).read_bytes();assert len(payload)==r['bytes']<=p['metadata_cap'] and sha(r['path'])==r['sha256'];assert sha(source['raw_path'])==source['raw_sha256'];assert d==load(out/f'case_{source["source_index"]}_delivery.json') and d['manual_views']==0
    if r.get('status')!='COMPLETE' or not isinstance(r.get('info'),dict):assert not d['admitted'];continue
    info=json.loads(payload);assert info==r['info'];identity=info.get('id',info.get('@id'));assert d['service_identity_matches']==(identity==source['service_id'])
    if not d['admitted']:continue
    assert identity==source['service_id'];W,H=source['canvas']['width'],source['canvas']['height'];w,h=source['delivered_dimensions'];assert w<=W and h<=H;scale=w/W if W>=H else h/H;error=abs(h-H*scale) if W>=H else abs(w-W*scale);assert error<=1;g=d['geometry'];assert g['scale']==scale and g['rounding_error']==error and g['not_original_pixel_identity'] and g['qualitative_readiness_only'];assert (info['width'],info['height']) in [(W,H),(w,h)];records=[info]+[x for x in info.get('profile',[]) if isinstance(x,dict)] if isinstance(info.get('profile',[]),list) else [info];limits={}
    for key in ['maxWidth','maxHeight','maxArea']:
        vals=[s[key] for s in records if key in s]
        if vals:assert all(type(v) is int and v>0 for v in vals);limits[key]=min(vals)
    assert limits==g['limits'] and w<=limits.get('maxWidth',w) and h<=limits.get('maxHeight',h) and w*h<=limits.get('maxArea',w*h)
    with Image.open(source['raw_path']) as image:
        image.load();assert image.format=='JPEG' and image.mode=='RGB' and image.size==(w,h) and getattr(image,'n_frames',1)==1 and image.getexif().get(274) in [None,1];assert hashlib.sha256(image.tobytes()).hexdigest()==d['jpeg_metadata']['decoded_sha256']
        for saved,kind,rect in zip(d['previews'],['WHOLE','CENTER'],[[0,0,w,h],[w//5,h//5,4*w//5,4*h//5]]):
            assert saved['kind']==kind and saved['rectangle']==rect and sha(saved['path'])==saved['sha256'];expected=image.crop(rect);expected.thumbnail((1800,1800),Image.Resampling.LANCZOS)
            with Image.open(saved['path']) as preview:
                preview.load();assert preview.size==expected.size==(saved['width'],saved['height']) and preview.tobytes()==expected.tobytes() and hashlib.sha256(preview.tobytes()).hexdigest()==saved['decoded_sha256']
            expected.close();views.append(dict(source_index=source['source_index'],kind=kind,path=saved['path'],sha256=saved['sha256']))
assert 'Ran 8 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');assert len(views)<=4;dump(out/'independent_delivery_audit.json',dict(status='pass_delivered_frame_metadata_and_preview_audit',P1=True,P2=True,admitted=delivery['admitted'],views=views,shared_JPEG_decoder_and_standard_JSON=True,no_admission_or_preview_helper_import=True,no_manual_or_native_views_yet=True));print(dict(admitted=delivery['admitted'],views=len(views)))
