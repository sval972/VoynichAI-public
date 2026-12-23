"""One immutable TLS acquisition per named TRAIN canvas, bounded overview aids."""
from pathlib import Path
from hashlib import sha256
from math import ceil,floor
import json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.E1520 import base
from PIL import Image
import ssl,urllib.request
OUT='results/E1532';REG='data/metadata/E1532_registration.json';PROTOCOL='experiments/E1532_REPEATED_FIGURE_CAPTION_PROTOCOL.md'
SOURCES=[dict(name='f67r',id=1006194,width=4972,height=3738),dict(name='f67v',id=1006195,width=5059,height=3753)]
for r in SOURCES:r['url']=f"https://collections.library.yale.edu/iiif/2/{r['id']}/full/full/0/default.jpg"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):raise ValueError('Redirect refused; no alternate source')


def scope_check(manifest,split):
    assert split['f67']['split']=='train' and set(split['f67']['pages'])=={'f67r1','f67r2','f67v1','f67v2'}
    for r in SOURCES:
        rows=[c for c in manifest['canvases'] if c['canvas_id'].endswith('/'+str(r['id']))];assert len(rows)==1;c=rows[0];assert c['label']=={'none':[r['name'][1:]]} and (c['width'],c['height'])==(r['width'],r['height']) and c['images'][0]['id']==r['url']
    assert manifest['rights'] is None


def main():
    reg=base.load(REG);assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items());scope_check(base.load('data/metadata/yale_canvases.json'),base.load('data/metadata/folio_split.json'))
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1532.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+'/acquisition_started.json',dict(freeze_commit=freeze,sources=SOURCES));completed=[];attempted=[];start=time.monotonic()
    try:
        with (ROOT/OUT/'acquisition_journal.jsonl').open('x',encoding='utf8') as journal:
            for r in SOURCES:
                assert time.monotonic()-start<120;attempted.append(r['name']);journal.write(json.dumps(dict(stage='BEFORE_SINGLE_GET',**r))+'\n');journal.flush();path=ROOT/f"data/raw/E1532/{r['name']}_{r['id']}_original.jpg";path.parent.mkdir(parents=True,exist_ok=True);digest=sha256();size=0
                opener=urllib.request.build_opener(NoRedirect(),urllib.request.HTTPSHandler(context=ssl.create_default_context()))
                with opener.open(r['url'],timeout=45) as response:
                    headers=dict(response.headers);base.write(OUT+f"/{r['name']}_response_headers.json",dict(status=response.status,headers=headers,url=response.geturl()));assert response.status==200 and response.geturl()==r['url'];assert 'image/jpeg' in response.headers.get('Content-Type','').lower()
                    with path.open('xb') as dest:
                        while True:
                            chunk=response.read(16384)
                            if not chunk:break
                            assert time.monotonic()-start<120
                            size+=len(chunk);assert size<=16*1024**2;dest.write(chunk);digest.update(chunk)
                assert size>1000
                with Image.open(path) as source:
                    assert source.format=='JPEG' and source.size==(r['width'],r['height']);source.load();box=(ceil(.05*source.width),ceil(.05*source.height),floor(.95*source.width),floor(.95*source.height));aid=source.crop(box);target=(1600,round(aid.height*1600/aid.width));aid=aid.resize(target,Image.Resampling.LANCZOS);overview=ROOT/OUT/f"{r['name']}_central_overview.png"
                    with overview.open('xb') as f:aid.save(f,format='PNG')
                record=r|dict(raw_path=str(path.relative_to(ROOT)).replace('\\','/'),bytes=size,sha256=digest.hexdigest(),decoded_JPEG_passes=1,overview_path=str(overview.relative_to(ROOT)).replace('\\','/'),overview_sha256=base.sha(str(overview.relative_to(ROOT))),view_box=list(box),overview_size=list(target),views_used=0,source_full_pixels_displayed=False)
                completed.append(record);base.write(OUT+f"/{r['name']}_acquisition.json",record);journal.write(json.dumps(dict(stage='ACQUIRED_NOT_YET_VIEWED',record=record))+'\n');journal.flush()
        base.write(OUT+'/acquisition_complete.json',dict(status='COMPLETE',freeze_commit=freeze,sources=completed,seconds=time.monotonic()-start,remaining_overview_views=2,maximum_conditional_crop_views=3));print(json.dumps(dict(status='COMPLETE',sources=completed,seconds=time.monotonic()-start)))
    except BaseException as e:
        base.write(OUT+'/acquisition_original_failure.json',dict(error_type=type(e).__name__,error=str(e),attempted=attempted,completed=completed,remaining_acquisition_and_views_retired=True,no_retry=True));raise


if __name__=='__main__':main()
