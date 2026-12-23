import sys
from pathlib import Path
from datetime import datetime,timezone
root=Path.cwd();sys.path.insert(0,str(root))
from tools.run_positional_inventory import dump,sha
pages=[]
for i in range(1,9):
 p=f'tmp/pdfs/E096_final/page-{i}.png';same=sha(p)==sha(f'tmp/pdfs/E096/page-{i}.png');assert same or i==3
 pages.append(dict(page=i,path=p,sha256=sha(p),inspection='Final rendering directly inspected' if i==3 else 'Pixel-identical PNG to directly inspected first-build page',same_as_first_build=same))
dump(root/'results/E096/v1/visual_qa.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),pdf_sha256=sha('output/pdf/voynich_decoder_controls_v0_2.pdf'),pages=pages,findings='All eight pages reviewed; legible tables, uncut figure and footer, no overlapping or clipped text. Section 4 semantic correction separately logged; final page 3 re-inspected.'))
