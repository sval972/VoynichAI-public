"""Fetch a small, metadata-matched Yale image pilot with explicit train isolation."""
import hashlib
import json
import io
from datetime import datetime,timezone
from pathlib import Path
from urllib.request import Request,urlopen
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
PAGES=['f106r','f106v','f78v']

def main():
    source=ROOT/'data/metadata/yale_canvases.json'
    metadata=json.loads(source.read_text('utf-8'))
    split=json.loads((ROOT/'data/metadata/folio_split.json').read_text('utf-8'))
    output=ROOT/'data/metadata/image_pilot_manifest.json'
    previous=json.loads(output.read_text('utf-8')) if output.exists() else {'images':[]}
    by_page={r['page']:r for r in previous['images']}
    for page in PAGES:
        assignments=[value['split'] for value in split.values() if page in value['pages']]
        assert assignments==['train'],(page,assignments)
        candidates=[c for c in metadata['canvases'] if c['label']=={'none':[page[1:]]}]
        assert len(candidates)==1,(page,len(candidates))
        canvas=candidates[0]
        body=canvas['images'][0]
        url=body['id']
        target=ROOT/f'data/images/yale/{page}.jpg'
        target.parent.mkdir(parents=True,exist_ok=True)
        if page in by_page and target.exists():
            assert hashlib.sha256(target.read_bytes()).hexdigest()==by_page[page]['sha256']
            print(f'{page}: cached and verified');continue
        if page in by_page:
            assert url==by_page[page]['url'],'Pinned source URL changed'
            url=by_page[page]['url']
        assert not target.exists(),'Untracked image must be reviewed'
        with urlopen(Request(url,headers={'User-Agent':'VoynichAI-research/0.1'}),timeout=60) as response:
            blob=response.read(30_000_001)
            assert len(blob)<=30_000_000,'Image exceeded budget'
            content_type=response.headers.get('Content-Type')
            resolved_url=response.url
        if page in by_page:
            assert hashlib.sha256(blob).hexdigest()==by_page[page]['sha256'],'Pinned image changed; do not replace source'
        with Image.open(io.BytesIO(blob)) as img:
            dimensions=list(img.size)
            assert dimensions==[canvas['width'],canvas['height']]
            img.verify()
        target.write_bytes(blob)
        if page in by_page:
            print(f'{page}: reacquired original bytes; manifest preserved');continue
        entry={'page':page,'split':'train','canvas_id':canvas['canvas_id'],'manifest_label':canvas['label'],
               'service':body.get('service'),'url':url,'resolved_url':resolved_url,
               'local_path':str(target.relative_to(ROOT)).replace('\\','/'),'sha256':hashlib.sha256(blob).hexdigest(),
               'bytes':len(blob),'dimensions':dimensions,'content_type':content_type,
               'retrieved_at':datetime.now(timezone.utc).isoformat(),'mapping_status':'exact_manifest_label_matched_visual_review_pending',
               'attribution':'Cipher manuscript (Voynich manuscript), Beinecke MS 408, Yale University Library.',
               'rights_note':'See source_inventory.json and corpus_sources.md; do not label these images CC0.'}
        by_page[page]=entry
        output.write_text(json.dumps({'canvas_inventory_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
            'protocol_sha256':hashlib.sha256((ROOT/'experiments/E003_image_audit_protocol.md').read_bytes()).hexdigest(),
            'images':list(by_page.values())},indent=2)+'\n',encoding='utf-8')
        print(f'{page}: {len(blob)} bytes, {dimensions}, sha256 {entry["sha256"]}',flush=True)

if __name__=='__main__':main()
