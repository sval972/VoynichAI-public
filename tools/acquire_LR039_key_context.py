from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import urlencode,unquote
import sys,time,urllib.request,urllib.error
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/LR039_scope_registration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
mode=sys.argv[1];assert mode in ('metadata','image')
out=Path('literature/raw/LR039');out.mkdir(parents=True,exist_ok=True)
if mode=='metadata':
    idx=load('literature/raw/LR038/index_metadata_extraction.json');resource=idx['advertised_djvu_images'][0]['resource'];name=unquote(resource.split('Fichier:',1)[1]).replace('_',' ')
    requests=[(p['printed'],'https://commons.wikimedia.org/w/api.php?'+urlencode(dict(action='query',format='json',prop='imageinfo',titles='File:'+name,iiprop='url|extmetadata|size|sha1',iiurlwidth='2309',iiurlparam=f'page{p["scan"]}-2309px'))) for p in reg['selected_pages']]
else:
    selected=load('data/metadata/LR039_preview_url_freeze.json')
    for p,h in selected['bindings'].items():assert sha(p)==h,p
    requests=[(p['printed'],p['advertised_url']) for p in selected['selected_previews']]
assert len(requests)<=5
for printed,url in requests:
    bodypath=out/(f'{mode}_page{printed}'+('.jpg' if mode=='image' else '.body'));receipt=out/f'{mode}_request_page{printed}.json';assert not bodypath.exists() and not receipt.exists()
    r=dict(printed_page=printed,mode=mode,requested_url=url,started_utc=datetime.now(timezone.utc).isoformat(),scope_sha256=sha('data/metadata/LR039_scope_registration.json'),TLS_verification_enabled=True,TLS_verification_succeeded=False,no_retry=True,constructed_metadata_API_request=mode=='metadata',frozen_advertised_preview_url=mode=='image');start=time.perf_counter()
    try:
        try:response=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'VoynichAI bounded public historical-source research'}),timeout=45)
        except urllib.error.HTTPError as e:response=e
        with response:
            r.update(status=response.status,headers=dict(response.headers),resolved_url=response.geturl(),TLS_verification_succeeded=True);body=response.read(reg['max_body_bytes']+1)
        bodypath.write_bytes(body);r.update(path=bodypath.as_posix(),bytes=len(body),sha256=sha(bodypath),within_cap=len(body)<=reg['max_body_bytes'])
        if mode=='image' and r['status']==200 and r['within_cap']:
            with Image.open(bodypath) as im:im.verify()
            with Image.open(bodypath) as im:r.update(format=im.format,size=list(im.size),whole_page_not_crop=True)
    except (urllib.error.URLError,TimeoutError) as e:r.update(remote_failure_type=type(e).__name__,remote_failure=str(e),no_body_received=True)
    r.update(finished_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-start);dump(receipt,r);print({k:r[k] for k in ('printed_page','mode','status','bytes','within_cap','remote_failure_type','seconds') if k in r})
