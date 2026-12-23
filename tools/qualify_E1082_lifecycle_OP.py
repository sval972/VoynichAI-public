from pathlib import Path
import sys,ast,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1082_io as io
from tools.E1082_lifecycle import parent
parent();checks=0
def check(v):
    global checks
    assert v;checks+=1
for role in ['ENGLISH','CHARACTERY']:
    c=dict(mode='DELIVERY',target_role=role);config=io.BASE+'/delivery_'+role+'.json';out=io.BASE+'/delivery_run/'+role;check(io.config_paths(c,config,out));check(io.source_cap(c,io.read(io.SPEC))==8388608)
    for wrong_config,wrong_out in [(config+'x',out),(config,out+'x'),(io.BASE+'/analysis_config.json',out),(config,io.BASE+'/run')]:
        try:io.config_paths(c,wrong_config,wrong_out);accepted=True
        except Exception:accepted=False
        check(not accepted)
check(io.config_paths(dict(mode='OBSERVATION'),io.BASE+'/analysis_config.json',io.BASE+'/run'));check(io.source_cap(dict(mode='OBSERVATION'),io.read(io.SPEC))==16384)
for c in [dict(mode='OTHER'),dict(mode='DELIVERY',target_role='OTHER'),{},dict(mode=True)]:
    try:io.config_paths(c,io.BASE+'/analysis_config.json',io.BASE+'/run');accepted=True
    except Exception:accepted=False
    check(not accepted)
for ret,want in [(dict(exit_code=0,output='OWNED\n'),True),(dict(exit_code=True,output='OWNED\n'),False),(dict(exit_code=0,output='OWNED'),False),(dict(exit_code=0,output='OWNED\n',session_id=1),False)]:
    try:accepted=io.exact_return(ret,b'OWNED\n')
    except Exception:accepted=False
    check(accepted is want)
for name,tag in [('data/metadata/E1082_delivery_qualification_v3.json','OP_E1082_delivery_qualification_v3'),('data/metadata/E1082_observation_qualification_v2.json','OP_E1082_observation_qualification_v2')]:
    q=io.read(name);check(q['status']=='PASS');io.guard(tag)
    for p,h in q['bindings'].items():check(io.sha(p)==h)
paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1082*')if p.is_file()and p.suffix=='.py']+['tools/E1071_delivery_A.py','tools/E1071_delivery_B.py','tools/E934_reference.py',io.SPEC]
for p in paths:
    if p.endswith('.py'):ast.parse(io.local(p).read_text());checks+=1
check(not io.local(io.BASE+'/source_view_intent.json').exists())
io.write('data/metadata/E1082_lifecycle_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,syntax_files=len(paths)-1,full_combined_path_qualification_SHA256=io.sha('data/metadata/E1082_observation_qualification_v2.json'),whole_parent_identity=True,source_calls=0,pixels=0,bindings={p:io.sha(p)for p in sorted(paths)}));print('E1082 exact lifecycle paths/owned return/syntax/unchanged qualification bindings PASS; zero source calls or pixels.')
