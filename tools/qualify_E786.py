from pathlib import Path
import sys,json,ast,subprocess,os,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E786_contract import pixels,closed_window
from tools.E786_reference import dimensions,reference_window
from tools.E786_io import write,now,BUNDLED,RENDERER
(R/'results/E786/v1').mkdir(parents=True,exist_ok=False)
tests=[([612,792,0,1],[1836,2376]),([612,792,90,1],[2376,1836]),([612,792,-90,1],[2376,1836]),([10.01,20.1,180,1],[31,61]),([0,100,0,1],None),([-1,100,0,1],None),([True,100,0,1],None),([612,792,45,1],None),([612,792,0.0,1],None),([612,792,0,2],None),([10000,10000,0,1],None),(['inf',792,0,1],None),(['nan',792,0,1],None)]
rows=[]
for args,want in tests:
    values=[float(x) if isinstance(x,str) and x in ['inf','nan'] else x for x in args]
    for fn in [pixels,dimensions]:
        try:actual=fn(*values)
        except ValueError:actual=None
        assert actual==want,(args,actual,want)
    rows.append(dict(arguments=args,expected=want))
valid=list(range(317,342));assert closed_window(valid)==reference_window(valid)==(317,341)
invalid=[valid[:-1],valid+[342],list(reversed(valid)),[316]+valid[1:],valid[:-1]+[340],None,tuple(valid),[True]+valid[1:]]
for value in invalid:
    for fn in [closed_window,reference_window]:
        try:fn(value)
        except ValueError:pass
        else:raise AssertionError('window')
write('results/E786/v1/exclusive_fixture.json',{'source_free':True})
for p,exc in [('results/E786/v1/exclusive_fixture.json',FileExistsError),('../outside_E786.json',ValueError)]:
    try:write(p,{})
    except exc:pass
    else:raise AssertionError('path')
paths=['tools/E786_contract.py','tools/E786_reference.py','tools/E786_io.py','tools/inspect_E786_geometry.py','tools/run_E786_geometry.py','tools/render_E786.py','tools/audit_E786_render.py','tools/run_E786_render_audit.py','tools/qualify_E786.py','tools/qualify_E786_runtime.py','tools/freeze_E786_code.py','tools/freeze_E786_observations.py','tools/audit_E786_final.py']
for p in paths:ast.parse((R/p).read_text(),filename=p)
p=subprocess.run([BUNDLED,'-X','utf8',str(R/'tools/qualify_E786_runtime.py')],cwd=R,env={k:v for k,v in os.environ.items() if k not in ['PYTHONPATH','PYTHONHOME']},capture_output=True,timeout=30)
for name,body in [('stdout',p.stdout),('stderr',p.stderr)]:
    with (R/f'results/E786/v1/runtime.{name}.bin').open('xb') as f:f.write(body)
assert p.returncode==0,p.stderr
v=subprocess.run([RENDERER,'-v'],cwd=R,capture_output=True,text=True,timeout=10);assert v.returncode==0,v.stderr
write('results/E786/v1/qualification.json',dict(utc=now(),status='PASS',source_free=True,no_historical_selected_geometry_or_pixels=True,geometry_cases=rows,valid_window=valid,invalid_windows=invalid,exclusive_path_controls=2,actual_installed_geometry_checks=3,AST_paths=paths,renderer=dict(path=RENDERER,version=(v.stdout+v.stderr).strip(),sha256=hashlib.sha256(Path(RENDERER).read_bytes()).hexdigest())))
print('PASS:13geometry/1valid+8invalidwindow/2path/3installedsyntheticpage checks')
