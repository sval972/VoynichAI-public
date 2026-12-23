from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E945_io as io
io.permit();r=io.read(io.REG);old=io.read('results/E943/v1/independent_audit.json');sources={}
for spec in r['role_sources']:sources[spec['role']]=dict(spec=spec,outline=next(x for x in old['metadata']['extractor_outlines']if x['role']==spec['role']))
io.write(io.BASE+'/window_config.json',dict(sources=sources));t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/E945_driver.py','window'],io.BASE+'/window_controller',60);io.write(io.BASE+'/window_controller_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout'];print('E945 section window controller ended; windows not humanread yet.')
