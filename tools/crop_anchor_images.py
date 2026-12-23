from pathlib import Path
from datetime import datetime,timezone
import sys
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
OUT=Path('results/E124/v1');choices=[dict(id='POROR',page='f15v',box=[790,560,1060,735],target='BAX_POROR'),dict(id='OROM',page='f16r',box=[1960,450,2350,640],target='BAX_OROM'),dict(id='TOROR',page='f16r',box=[360,1130,640,1320],target='BAX_TOROR')]
assert not (OUT/'crop_choices.json').exists();dump(OUT/'crop_choices.json',dict(chosen_utc=datetime.now(timezone.utc).isoformat(),basis='Post-overview coordinate localization of three registered text targets; exploratory locator choices only, no new word/pattern selection',choices=choices))
folder=Path('data/images/E124/crops');folder.mkdir();rows=[]
for c in choices:
 p=Path('data/images/E124/originals')/(c['page']+'.jpg');im=Image.open(p);assert 0<=c['box'][0]<c['box'][2]<=im.width and 0<=c['box'][1]<c['box'][3]<=im.height;out=folder/(c['id']+'.png');im.crop(c['box']).save(out);rows.append(dict(**c,path=out.as_posix(),sha256=sha(out),source=p.as_posix(),source_sha256=sha(p),created_utc=datetime.now(timezone.utc).isoformat()))
dump(OUT/'crops.json',rows);print('Three exact source-pixel crops saved')

