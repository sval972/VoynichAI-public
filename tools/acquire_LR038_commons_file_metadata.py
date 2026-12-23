from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import urlencode,unquote,urlparse
import sys,time,urllib.request,urllib.error
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/LR038_scope_registration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
idx=load('literature/raw/LR038/index_metadata_extraction.json');assert sha(idx['source_path'])==idx['source_sha256']
matches=[a for a in idx['selected_anchors'] if a['text'].strip()=='254']
assert len(matches)==1 and '.djvu/260' in matches[0]['attributes']['href']
assert len(idx['advertised_djvu_images'])==1
resource=idx['advertised_djvu_images'][0]['resource'];name=unquote(resource.split('Fichier:',1)[1]).replace('_',' ')
params=dict(action='query',format='json',prop='imageinfo',titles='File:'+name,iiprop='url|extmetadata|size|sha1',iiurlwidth='2309',iiurlparam='page260-2309px')
url='https://commons.wikimedia.org/w/api.php?'+urlencode(params)
out=Path('literature/raw/LR038');bodypath=out/'commons_file_metadata.body';receipt=out/'metadata_request2.json';assert not bodypath.exists() and not receipt.exists()
r=dict(request_index=2,role='independent_file_provenance_and_advertised_page_preview',requested_url=url,constructed_public_Metadata_API_request=True,observed_file_resource=resource,observed_printed_page254_scan_index=260,started_utc=datetime.now(timezone.utc).isoformat(),TLS_verification_enabled=True,TLS_verification_succeeded=False,no_retry=True,scope_sha256=sha('data/metadata/LR038_scope_registration.json'))
start=time.perf_counter()
try:
    try: response=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'VoynichAI bounded public-source provenance research'}),timeout=reg['max_seconds_per_request'])
    except urllib.error.HTTPError as e:response=e
    with response:
        r.update(status=response.status,headers=dict(response.headers),resolved_url=response.geturl(),TLS_verification_succeeded=True);body=response.read(reg['max_body_bytes']+1)
    bodypath.write_bytes(body);r.update(path=bodypath.as_posix(),bytes=len(body),sha256=sha(bodypath),within_cap=len(body)<=reg['max_body_bytes'],successful_JSON_candidate=response.status==200 and body.lstrip().startswith(b'{'))
except (urllib.error.URLError,TimeoutError) as e:r.update(remote_failure_type=type(e).__name__,remote_failure=str(e),no_body_received=True)
r.update(finished_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-start);dump(receipt,r);print({k:v for k,v in r.items() if k!='headers'})
