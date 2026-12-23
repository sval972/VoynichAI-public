from pathlib import Path
from datetime import datetime,timezone
from fractions import Fraction
import sys,time,urllib.request,urllib.error,urllib.parse,subprocess,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E433_git_blob import validate
from tools.E435_region_geometry import crop_plan
p=load('data/metadata/E436_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E436/v1');o.mkdir(parents=True,exist_ok=False);raw=Path('data/raw/E436_TRAIN_frame');raw.mkdir(parents=True,exist_ok=False);start=time.monotonic();receipts=[];status='incomplete'
q=subprocess.run([sys.executable,'-m','unittest','tests.test_E435_region_geometry','tests.test_annotation_geometry'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 21 tests' in q.stderr
class Redirect(urllib.request.HTTPRedirectHandler):
    def __init__(self,url):self.count=0;self.original=urllib.parse.urlsplit(url)
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        self.count+=1;u=urllib.parse.urlsplit(newurl)
        if self.count>2 or u.scheme!='https' or (u.netloc,u.path,u.query)!=(self.original.netloc,self.original.path,self.original.query):raise ValueError('Redirect outside fixed source resource')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def get(name,url,cap):
    assert len(receipts)<2;target=raw/name;partial=raw/(name+'.partial');assert not target.exists() and not partial.exists();r=dict(name=name,url=url,status='incomplete',received_bytes=0,partial_path=partial.as_posix());receipts.append(r);dump(o/'receipts.json',receipts);redirect=Redirect(url)
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'VoynichAI bounded TRAIN source-frame check'})
        try:response=urllib.request.build_opener(redirect).open(req,timeout=30)
        except urllib.error.HTTPError as e:response=e
        with response,partial.open('xb') as out:
            r['HTTP_status']=response.status;r['headers']=dict(response.headers)
            while True:
                chunk=response.read(4096)
                if not chunk:break
                out.write(chunk);out.flush();r['received_bytes']+=len(chunk)
                if r['received_bytes']>cap or time.monotonic()-start>p['maximum_seconds']:raise ValueError('Source transfer cap; received bytes preserved')
        assert r['HTTP_status']==200,'HTTP source resource failure'
        if name=='raw_candidate.jpg':assert r['headers'].get('Content-Type',r['headers'].get('content-type','')).split(';')[0].lower().startswith('image/'),'Non-image response: preserved, no polygon request or interpretation'
        if name=='polygons.json':validate(partial.read_bytes(),p['polygon_bytes'],p['polygon_git_blob_sha1'])
        partial.rename(target);r.update(status='pass',raw_path=target.as_posix(),sha256=sha(target),redirects=redirect.count);dump(o/'receipts.json',receipts);return target
    except BaseException as e:r.update(error=dict(type=type(e).__name__,message=str(e)),redirects=redirect.count,partial_sha256=sha(partial) if partial.exists() else None);dump(o/'receipts.json',receipts);raise
try:
    image=get('raw_candidate.jpg',p['source_url'],p['maximum_image_bytes']);from PIL import Image
    with Image.open(image) as im:
        assert im.width*im.height<=p['maximum_decoded_pixels'];im.load();size=list(im.size);mode=im.mode;fmt=im.format
    polygon=get('polygons.json',p['polygon_url'],p['maximum_polygon_bytes']);source=json.loads(polygon.read_text(encoding='utf8'),parse_float=Fraction);declared=source['imageWH'];assert all(type(v) is int for v in declared) and len(declared)==2;regions=source['polygons'];selected=[r for r in regions if type(r.get('id')) is int and r['id']==p['selected_region_id']];plan=None;geometry_error=None
    try:
        if len(selected)!=1:raise ValueError('Selected source region unavailable/nonunique')
        plan=crop_plan(selected[0],size)
    except (ValueError,KeyError,TypeError) as e:geometry_error=dict(type=type(e).__name__,message=str(e))
    pass_frame=size==declared==p['expected_size'] and plan is not None and plan['source_envelope_contained'] and not plan['empty_display'];dump(o/'source_frame.json',dict(image_path=image.as_posix(),image_sha256=sha(image),actual_size=size,mode=mode,format=fmt,polygon_path=polygon.as_posix(),polygon_sha256=sha(polygon),declared_size=declared,source_region_entries=len(regions),selected_region_id=p['selected_region_id'],geometry_error=geometry_error,F2='PASS_DIMENSIONS_AND_SELECTED_ENVELOPE' if pass_frame else 'FAIL_OR_UNKNOWN',original_Yale_scan_crop_binding='UNKNOWN',author_derived_current_asset_not_original_truth=True));dump(o/'derived_crop_plan.json',dict(frozen_before_any_view_utc=datetime.now(timezone.utc).isoformat(),raw_image_sha256=sha(image),polygon_sha256=sha(polygon),plan=plan,all_views_permitted=pass_frame,selected_region_fixed_before_data=True))
    dump(o/'exposure_log.json',dict(utc=datetime.now(timezone.utc).isoformat(),frozen_preregistration_sha256=sha('data/metadata/E436_preregistration.json'),physical_group='f85_f86',role='TRAIN',author_derived_raw_image_acquired=1,source_polygon_table_acquired=1,polygon_text_descriptions_not_used_as_linguistic_features=True,manual_views_before_preparation=0,no_native_VAL_FINAL_or_knownscript_VAL_FINAL_new_exposure=True,no_existing_witness_tokenization_or_label_changes=True));status='pass'
except BaseException as e:dump(o/'failure.json',dict(type=type(e).__name__,message=str(e),requests=len(receipts)));raise
finally:dump(o/'producer_summary.json',dict(status=status,body_seconds=time.monotonic()-start,requests=len(receipts),received_bytes=sum(r['received_bytes'] for r in receipts),no_other_images_tables_API_except_fixed_public_image_route_glosses_fonts_or_external_code_execution=True))
print(dict(status=status,F2='PASS' if pass_frame else 'FAIL_OR_UNKNOWN',size=size,declared=declared,regions=len(regions)))
