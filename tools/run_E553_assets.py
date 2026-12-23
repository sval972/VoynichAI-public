from pathlib import Path
from datetime import datetime,timezone
import sys,urllib.request,urllib.error,time
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E464_capped_metadata import copy_body,resource_allowed
from src.corpus.bounded_tar_headers import copy_exact_regular
from src.imaging.fixed_base_tiff import inspect
p=load('data/metadata/E553_preregistration.json');verify_bindings(p['bindings']);b=load('data/metadata/E553_asset_stage_binding.json');verify_bindings(b['bindings']);assert sha(b['archive_path'])==b['archive_SHA256'];out=Path('results/E553/assets');out.mkdir(parents=True,exist_ok=False);raw=Path('data/raw/E553_additional_TRAIN');raw.mkdir(parents=True,exist_ok=False);rows=[]
class Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        if not resource_allowed(req.full_url,newurl):raise ValueError('Crossresource redirect refused')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
for case in b['cases']:
    identity=case['image_id'];record=dict(image_id=identity,page=case['page'],no_native_pixel_decode=True);caseout=out/identity;caseout.mkdir(exist_ok=False)
    if not case['coverage']['source_acquisition_requested']:record['status']='SKIPPED_NO_TARGET';dump(caseout/'asset_receipt.json',record);rows.append(record);continue
    try:
        assert case['selection']['status']=='EXACT_DECLARED_ROUTE_CANDIDATE' and case['primary_metadata_dimensions_match'] and 0<case['selection']['member']['size']<=b['max_selected_file_bytes'];folder=raw/identity;folder.mkdir(exist_ok=False);part=folder/'selected_TRAIN.tif.partial';receipt=copy_exact_regular(b['archive_path'],case['selection']['member'],part,b['max_copy_seconds']);final=folder/'selected_TRAIN.tif';part.rename(final);receipt['raw_path']=final.as_posix();header=inspect(final,*case['expected_dimensions']);record.update(TIFF_receipt=receipt,TIFF_header=header);dump(caseout/'TIFF_copy_and_header.json',dict(receipt=receipt,header=header))
        url=case['primary_URL'];started=time.monotonic();primary=dict(URL=url,verified_TLS=True,max_requests=1,no_retry=True);jpgpart=folder/'primary_Yale.jpg.partial'
        request=urllib.request.Request(url,headers={'User-Agent':'VoynichAI exact additional TRAIN frame comparison','Accept-Encoding':'identity'})
        try:response=urllib.request.build_opener(Redirect()).open(request,timeout=30)
        except urllib.error.HTTPError as error:response=error
        primary.update(HTTP_status=response.status,response_headers=dict(response.headers));dump(caseout/'primary_response_headers.json',primary);assert response.status==200
        with response,jpgpart.open('xb') as file:copy_body(response,file,b['max_primary_bytes'],started+b['max_primary_seconds'])
        jpg=folder/'primary_Yale.jpg';jpgpart.rename(jpg);primary.update(raw_path=jpg.as_posix(),bytes=jpg.stat().st_size,sha256=sha(jpg))
        with Image.open(jpg) as image:primary.update(format=image.format,dimensions=list(image.size),mode=image.mode,orientation=image.getexif().get(274))
        primary['metadata_ready']=primary['format']=='JPEG' and primary['dimensions']==case['expected_dimensions'] and primary['mode']=='RGB' and primary['orientation'] in [None,1];record.update(primary_receipt=primary,status='ASSETS_READY_METADATA_ONLY' if primary['metadata_ready'] and header['status']=='QUALIFIED_FIXED_FRAME_ZERO_CANDIDATE' else 'REFUSED_ASSET_METADATA');dump(caseout/'primary_receipt.json',primary)
    except Exception as error:record.update(status='REFUSED_ASSET_STAGE',error=dict(type=type(error).__name__,message=str(error)))
    dump(caseout/'asset_receipt.json',record);rows.append(record);print(dict(image_id=identity,status=record['status']),flush=True)
requested=[r for r in rows if r['status']!='SKIPPED_NO_TARGET'];dump(out/'summary.json',dict(status='COMPLETE_BOUNDED_ASSET_ATTEMPTS',cases=rows,requested_images=len(requested),P3_all_requested_assets_ready=all(r['status']=='ASSETS_READY_METADATA_ONLY' for r in requested) if requested else 'NOT_EVALUATED',no_native_image_pixels_or_manual_views=True));target=Path('data/metadata/E553_source_acquisition_exposure.json');assert not target.exists();dump(target,dict(utc=datetime.now(timezone.utc).isoformat(),image_ids=[r['image_id'] for r in rows],original_TRAIN_groups=sorted({c['folio_group'] for c in b['cases']}),new_manual_views=0,source_bytes_and_metadata_only=True,raw_partial_failures_retained=True))
