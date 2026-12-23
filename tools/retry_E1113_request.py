"""Consume the one registered same-URL retry after sandbox socket refusal."""
import io,json,time
from datetime import datetime,timezone
from urllib.request import urlopen,Request
from PIL import Image
from fetch_E1113 import ROOT,load,dump,sha

def main():
    assert not (ROOT/'results/E1113/v1/request_2.json').exists()
    assert not (ROOT/'results/E1113/v1/retry_started.json').exists()
    old=load('results/E1113/v1/acquisition.json')
    assert old['status']=='failed' and len(old['attempts'])==1
    assert 'PermissionError' in old['attempts'][0]['error']
    reg=load('data/metadata/E1113_preregistration.json')
    for p,h in reg['bindings'].items():assert sha(p)==h,p
    url=old['url'];assert url=='https://collections.library.yale.edu/iiif/2/1006264/full/full/0/default.jpg'
    dump('results/E1113/v1/retry_started.json',dict(utc=datetime.now(timezone.utc).isoformat(),
        code_sha256=sha('tools/retry_E1113_request.py'),unchanged_scientific_scope=True,
        prior_failure_preserved=True,remaining_requests_after_this=0))
    start=time.monotonic();r=dict(attempt=2,url=url,utc=datetime.now(timezone.utc).isoformat(),success=False)
    receipt=dict(status='failed',prior_acquisition='results/E1113/v1/acquisition.json')
    try:
        with urlopen(Request(url,headers={'User-Agent':'VoynichAI-local-research/0.1'}),timeout=45) as response:
            blob=response.read(30_000_001);r.update(status=response.status,resolved_url=response.url,
                content_type=response.headers.get('Content-Type'),headers=dict(response.headers))
        assert len(blob)<=30_000_000
        with Image.open(io.BytesIO(blob)) as im:assert list(im.size)==[2641,3787];im.verify()
        p='data/images/E1113/f108r.jpg';assert not (ROOT/p).exists();(ROOT/p).write_bytes(blob)
        preview='data/images/E1113/f108r_navigation.jpg';assert not (ROOT/preview).exists()
        with Image.open(ROOT/p) as im:
            size=(1000,round(im.height*1000/im.width));im.resize(size,Image.Resampling.LANCZOS).save(ROOT/preview,quality=90)
        receipt.update(status='acquired',path=p,sha256=sha(p),bytes=len(blob),dimensions=[2641,3787],
            preview=preview,preview_sha256=sha(preview),preview_size=list(size),
            preview_derivation='LANCZOS width1000 JPEG90 navigation only')
        r['success']=True
    except Exception as exc:r['error']=repr(exc)
    r['seconds']=time.monotonic()-start;dump('results/E1113/v1/request_2.json',r)
    receipt.update(attempt=r,remaining_requests=0,attribution=old['attribution'],rights=old['rights'])
    dump('results/E1113/v1/acquisition_retry.json',receipt)
    print(receipt['status'],receipt.get('bytes'),r['seconds'])
if __name__=='__main__':main()
