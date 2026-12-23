from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E847_io as io
from tools.E847_inventory import analyze
io.verify();reg=io.read('data/metadata/E847_preregistration.json');obs=[io.read(p.relative_to(R).as_posix()) for p in sorted(io.local(io.BASE+'/observations').glob('*_observation.json'))];value=io.read('data/metadata/E847_inventory_input.json');result=analyze(obs,value,reg['fixed_PDF_pages']);io.write(io.BASE+'/inventory.json',dict(utc=io.now(),input_sha256=io.sha('data/metadata/E847_inventory_input.json'),value=result));print(result['P2']['counts'])
