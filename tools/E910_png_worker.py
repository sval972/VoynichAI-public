from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E910_io as io
from tools.E910_contract import png
rp,out=sys.argv[1:];reg=io.read(rp);plan=io.read(out+'/geometry.json')['producer'];pad=len(str(plan['page_count']));rows=[]
for p in plan['pages']:rows.append(dict(PDF_page=p['PDF_page'],**png(out+'/pages/page-'+str(p['PDF_page']).zfill(pad)+'.png',p['pixels'])))
assert sorted(x.name for x in io.local(out+'/pages').iterdir())==['page-'+str(n).zfill(pad)+'.png' for n in reg['fixed_PDF_pages']]
assert sum(x['bytes'] for x in rows)<=reg['max_compressed_bytes']
io.write(out+'/pre_view_audit.json',dict(utc=io.now(),ready=True,pages=rows,compressed_bytes=sum(x['bytes'] for x in rows)));print('All full-frame PNG checks complete')
