"""One literal Yale image, bounded request, immutable receipts and cache."""
import io,json,hashlib,time
from pathlib import Path
from datetime import datetime,timezone
from urllib.request import urlopen,Request
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
def dump(p,v):
    with (ROOT/p).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
def main():
    assert not (ROOT/'results/E1113/v1/acquisition_started.json').exists()
    reg=load('data/metadata/E1113_preregistration.json')
    for p,h in reg['bindings'].items():assert sha(p)==h,p
    assert sha('results/E1113/v1/selection.json')==load('data/metadata/E1113_selection_freeze.json')['selection_sha256']
    selection=load('results/E1113/v1/selection.json');canvas=selection['canvas']
    assert load('data/metadata/folio_split.json')['f108']['split']=='train'
    url=canvas['images'][0]['id'];assert url=='https://collections.library.yale.edu/iiif/2/1006264/full/full/0/default.jpg'
    cache=ROOT/'data/images/E1113';cache.mkdir(parents=True,exist_ok=False)
    dump('results/E1113/v1/acquisition_started.json',dict(utc=datetime.now(timezone.utc).isoformat(),url=url))
    start=time.monotonic();blob=None;attempts=[]
    for attempt in range(2):
        row=dict(attempt=attempt+1,utc=datetime.now(timezone.utc).isoformat(),url=url)
        try:
            with urlopen(Request(url,headers={'User-Agent':'VoynichAI-local-research/0.1'}),timeout=45) as response:
                blob=response.read(30_000_001)
                row.update(status=response.status,resolved_url=response.url,content_type=response.headers.get('Content-Type'),headers=dict(response.headers))
            if len(blob)>30_000_000:raise ValueError('30MB cap exceeded')
            with Image.open(io.BytesIO(blob)) as im:
                if list(im.size)!=[canvas['width'],canvas['height']]:raise ValueError('Unexpected dimensions')
                im.verify()
            row['success']=True
        except Exception as exc:
            row.update(success=False,error=repr(exc));blob=None
        attempts.append(row);dump(f'results/E1113/v1/request_{attempt+1}.json',row)
        if blob is not None:break
        # Sandbox permission failures require a separately approved same-URL action,
        # never a bypass. The original failure remains and no silent script restart.
        if any(word in row['error'].lower() for word in ('permission','access is denied')):break
    receipt=dict(status='failed',attempts=attempts,seconds=time.monotonic()-start,url=url)
    if blob is not None:
        p='data/images/E1113/f108r.jpg';(ROOT/p).write_bytes(blob)
        preview='data/images/E1113/f108r_navigation.jpg'
        with Image.open(ROOT/p) as im:
            size=(1000,round(im.height*1000/im.width));im.resize(size,Image.Resampling.LANCZOS).save(ROOT/preview,quality=90)
        receipt.update(status='acquired',path=p,sha256=sha(p),bytes=len(blob),dimensions=[canvas['width'],canvas['height']],
            preview=preview,preview_sha256=sha(preview),preview_size=list(size),
            preview_derivation='LANCZOS width1000 JPEG90 navigation only; not source-pixel evidence')
    receipt.update(attribution='Cipher manuscript (Voynich manuscript), Beinecke MS408, Yale University Library.',
        rights='Local research only; manifest rights URI absent; not CC0.')
    dump('results/E1113/v1/acquisition.json',receipt)
    print(receipt['status'],receipt.get('bytes'),receipt['seconds'])

if __name__=='__main__':main()
