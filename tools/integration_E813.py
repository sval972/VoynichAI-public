"""Actual source-free producer/checker subprocess paths, synthetic outer guards."""
from pathlib import Path
import sys,json,hashlib,os,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E813_io as io
from tools.E813_fixtures import fixtures
from PIL import Image
base=io.BASE+'/integration';io.local(base).mkdir(exist_ok=False);saved=io.R;cases=[]
for mode in ['complete','unsupported_mode']:
    root=io.local(base+'/'+mode);root.mkdir();(root/'tools').mkdir();(root/'tmp').mkdir();(root/'cache').mkdir()
    for name in ['E813_io.py','E813_model.py','E813_reference.py','E813_pixels.py','measure_E813.py','audit_E813.py']:(root/'tools'/name).write_bytes((R/'tools'/name).read_bytes())
    io.R=root
    try:
        def put(p,x):io.local(p).parent.mkdir(parents=True,exist_ok=True);io.write(p,x)
        path='synthetic.png';im=Image.new('L' if mode=='complete' else 'RGBA',(288,192),255 if mode=='complete' else (255,255,255,255));figures=[]
        for f in fixtures():
            slot=f['slot'];dx=((slot-1)//2)*96;dy=((slot-1)%2)*96
            for x,y in f['foreground']:im.putpixel((x+dx,y+dy),0 if mode=='complete' else (0,0,0,255))
            def shifted(b):return [b[0]+dx,b[1]+dy,b[2]+dx,b[3]+dy]
            figures.append(dict(slot=slot,whole=shifted(f['whole']),body_hint=shifted(f['body_hint']),affix_hint=shifted(f['affix_hint'])))
        im.save(root/path);h=io.sha(path)
        put('data/metadata/E813_preregistration.json',dict(source_image_path=path,source_image_sha256=h,thresholds=[128,64,192],bindings={path:h}));put('data/metadata/E813_code_freeze.json',dict(bindings={},runtime_files=[]));put('results/E812/v1/observations/13_observation.json',dict(figures=figures,pixels=[288,192]))
        io.local(io.BASE).mkdir(parents=True,exist_ok=True);x=io.owned([io.BUNDLED,'-X','utf8','tools/measure_E813.py'],io.BASE+'/producer',30);io.write(io.BASE+'/producer_supervisor.json',x);assert x['child_ended'] and x['returncode']==0 and not x['timeout']
        for tag in ['E813_qualification_v1','OP_E813_integration_v1','E813_freeze_v1','E813_run_v1']:
            p='logs/storage_resume_2026_10_03/'+tag;put(p+'_guard.json',dict(worker_returncode=0,stop_reason=None,storage_events=[],worker_pid=os.getpid(),finished_utc=io.now(),SYNTHETIC_GUARD=True));io.local(p+'.log').write_text('SYNTHETIC')
        y=io.owned([io.BUNDLED,'-X','utf8','tools/audit_E813.py'],io.BASE+'/audit',30);io.write(io.BASE+'/audit_supervisor.json',y);assert y['child_ended'] and y['returncode']==0 and not y['timeout']
        a=io.read(io.BASE+'/independent_audit.json');assert a['P1']==('PRIMARY6OF6_PASS' if mode=='complete' else 'NOT_READY');cases.append(dict(mode=mode,actual_producer_and_independentchecker_subprocesses=True,synthetic_outer_guards=True,source_free=True,P1=a['P1']))
    finally:io.R=saved
io.write(io.BASE+'/integration.json',dict(utc=io.now(),status='PASS',cases=cases,no_source_body_or_views=True));print(json.dumps(dict(status='PASS',actual_subprocess_stage_cases=len(cases))))
