"""Index only frozen physical pages. Produce low-pass page silhouettes for localization."""
import hashlib
import io
import json
from pathlib import Path
import urllib.request
from PIL import Image, ImageDraw

PAGES = ('098v','099r','106r','106v','108r','109r','100r','100v','104r','104v','105v')
def run():
    root = Path('literature/raw/SURIANO_NOTES')
    manifest = json.loads(Path('tmp/suriano_manifest02.json').read_bytes())
    out = Image.new('RGB', (4*172, 3*250), 'white')
    draw = ImageDraw.Draw(out)
    receipt = {}
    for index, p in enumerate(PAGES):
        canvas = next(s for s in manifest['items'] if '02_'+p in s['id'])
        url = canvas['items'][0]['items'][0]['body']['id'].replace('/full/max/', '/full/1200,/')
        path = root / ('page_'+p+'.jpg')
        if not path.exists():
            path.write_bytes(urllib.request.urlopen(url, timeout=24).read())
        img = Image.open(io.BytesIO(path.read_bytes())).convert('L')
        receipt[p] = [canvas['id'], url, list(img.size), hashlib.sha256(path.read_bytes()).hexdigest()]
        img.thumbnail((72,99),Image.Resampling.BOX)
        x,y = (index%4)*172, (index//4)*250
        out.paste(img.resize((144,198)), (x,y+20))
        draw.text((x,y), p,fill='black')
    out.save('tmp/suriano_page_silhouettes.png')
    Path('tmp/suriano_image_sources.json').write_text(json.dumps(receipt,indent=2))
if __name__ == '__main__':
    run()

