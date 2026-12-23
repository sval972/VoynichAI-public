from pathlib import Path
from datetime import datetime,timezone
import json,sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E812_reference import selection,readiness
B='results/E812/v1';read=lambda p:json.loads((R/p).read_text());sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
now=lambda:datetime.now(timezone.utc).isoformat()
def write(p,x):
    with (R/p).open('x') as f:json.dump(x,f,indent=2);f.write('\n')

def frozen():
    bindings={}
    for name in ['preregistration','code_freeze']:
        p='data/metadata/E812_'+name+'.json';x=read(p);bindings[p]=sha(p)
        for p,h in x['bindings'].items():assert (R/p).resolve().is_relative_to(R) and sha(p)==h,p;bindings[p]=h
    reg=read('data/metadata/E812_preregistration.json');assert selection(reg['image'])
    assert sha(reg['source_path'])==reg['bindings'][reg['source_path']]
    for x in read('data/metadata/E812_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(x['path']).read_bytes()).hexdigest()==x['sha256']
    return reg,bindings

def pre_view():
    from PIL import Image
    reg,b=frozen();r=reg['image'];old=read('results/E807/v1/pre_view_audit.json');assert old['ready'] and [x for x in old['pages'] if x['PDF_page']==13]==[r]
    o=read('results/E807/v1/observations/13_observation.json');assert o['view_status']=='COMPLETE' and all(o[k]==r[k] for k in r) and sha(r['path'])==r['sha256']
    with Image.open(R/r['path']) as im:assert im.format=='PNG' and list(im.size)==r['pixels'];im.verify()
    with Image.open(R/r['path']) as im:im.load()
    write(B+'/pre_view_audit.json',dict(utc=now(),ready=True,image=r,bindings=b,full_decode=True,new_rendering=False))
    print(json.dumps(dict(ready=True,repeat=True,pages=1)))

def final():
    reg,bindings=frozen();a=read(B+'/pre_view_audit.json');assert a['ready']
    g=read('logs/storage_resume_2026_10_03/OP_E812_pre_view_v1_guard.json');s=read(B+'/pre_view_supervisor.json');l=read(B+'/pre_view_launch.json')
    assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'] and s['child_ended'] and s['returncode']==0 and not s['timeout'] and s['child_pid']==l['child_pid'] and s['parent_pid']==l['parent_pid']==g['worker_pid'] and l['utc']<=a['utc']<=s['utc']<=g['finished_utc']
    for k in ['stdout','stderr']:assert sha(s[k+'_raw']['path'])==s[k+'_raw']['sha256']
    folder=R/B/'observations';assert len(list(folder.glob('*_view_intent.json')))==len(list(folder.glob('*_observation.json')))==1
    intent=read(B+'/observations/13_view_intent.json');o=read(B+'/observations/13_observation.json');r=reg['image'];assert all(intent[k]==r[k] for k in r) and g['finished_utc']<=intent['utc']<=o['utc'] and o['single_view_attested'] is True and o['tool']=='view_image original'
    p1=readiness(o,r)
    if o['view_status']!='COMPLETE':
        stop=read(B+'/observations/stop.json');assert stop['reason']=='INCOMPLETE_NO_RETRY' and stop['last_PDF_page']==13 and stop['utc']>=o['utc']
    else:assert not (folder/'stop.json').exists()
    d=read(B+'/observations/role_decision.json');assert d['P1']==p1 and d['numerical_measurement_run'] is False and d['utc']>=o['utc']
    for p,h in a['bindings'].items():assert sha(p)==h;bindings[p]=h
    for tag in ['E812_qualification_v1','E812_freeze_v1','OP_E812_pre_view_v1']:
        x=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert x['worker_returncode']==0 and not x['storage_events'] and not x['stop_reason']
        for suffix in ['.log','_guard.json']:
            p='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[p]=sha(p)
    for p in (R/B).rglob('*'):
        if p.is_file():bindings[p.relative_to(R).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
    out=dict(utc=now(),P0='PASS_SCOPED_PROVENANCE',P1=p1,P2='NUMERICAL_MEASUREMENT_NOT_RUN',P3='NATIVE_TRANSFER_AND_FULL_ENCODER_NOT_READY',pages_viewed=[13],repeat_events=1,new_distinct_pages=0,roles_not_pixel_ownership_truth=True,single_semantic_observer=True,bindings=bindings,checked_bindings=len(bindings))
    write(B+'/independent_audit.json',out);print(json.dumps({k:out[k] for k in ['P0','P1','P2','checked_bindings']}))

if __name__=='__main__':pre_view() if sys.argv[1:]==['--pre-view'] else final() if not sys.argv[1:] else (_ for _ in ()).throw(ValueError('mode'))
