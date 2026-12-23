from pathlib import Path
import json,hashlib
from PIL import Image
out=Path('results/E121/v1/crops');out.mkdir();rows=[]
for n,name,box in [(121,'entry_start',[150,1720,1640,2520]),(122,'entry_continuation',[350,150,1560,400])]:
 source=Path(f'results/E121/v1/scans/pdf_page_{n:03d}.png');img=Image.open(source);crop=img.crop(box);p=out/(name+'.png');crop.save(p);rows.append(dict(source=source.as_posix(),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),pdf_page=n,box=box,path=p.as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),mode='unmodified pixel crop, no text repair'))
Path('results/E121/v1/crops.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
