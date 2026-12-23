from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E868_io as io
from tools.E868_tooling import load
from tools.E868_inputs import canonical
mode,source,out=sys.argv[1:];assert io.synthetic(source) and io.synthetic(out) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode;Requirement,SpecifierSet,Version=load(mode);data=io.read(source);results=[]
for case in data['cases']:
 try:
  if case['type']=='specifier':result=SpecifierSet(case['input']).contains(Version(case['version']),prereleases=True)
  elif case['type']=='marker':result=Requirement('SYNTHETIC; '+case['input']).marker.evaluate(environment=case.get('environment',data['environment']).copy())
  else:
   req=Requirement(case['input']);result=dict(name=canonical(req.name),extras=sorted(canonical(x) for x in req.extras),specifiers=sorted([s.operator,s.version] for s in req.specifier),URL_present=req.url is not None,applicable=req.marker is None or req.marker.evaluate(environment=data['environment'].copy()))
 except ValueError:result='INVALID'
 assert result==case['expected'],(case['label'],result,case['expected']);results.append(dict(label=case['label'],result=result))
assert not any(n in sys.modules for n in ['torch','open_clip','timm','numpy','PIL'])
io.write(out,dict(utc=io.now(),mode=mode,source_SHA256=io.sha(source),all_manual_expected=True,results=results));print(json.dumps(dict(mode=mode,cases=len(results),status='PASS')))
