from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E919_io as io
from tools.E911_contract import png
out=sys.argv[1];p=io.read(out+'/geometry.json')['producer'];pad=len(str(p['page_count']));rows=[]
for page in p['pages']:
 name=out+'/pages/page-'+str(page['PDF_page']).zfill(pad)+'.png'
 rows.append(dict(PDF_page=page['PDF_page'],**png(name,page['pixels'])))
assert sorted(x.name for x in io.local(out+'/pages').iterdir())==['page-'+str(n).zfill(pad)+'.png'for n in range(1,5)]
assert sum(x['bytes']for x in rows)<=24*2**20
io.write(out+'/frames.json',dict(ready=True,pages=rows))
