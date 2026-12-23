"""Separate fixed-repeat source/PNG/record verifier."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E818_reference import image,observation
B='results/E818/v1'
read=lambda p:json.loads((R/p).read_text(encoding='utf8'));sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest();now=lambda:datetime.now(timezone.utc).isoformat()
def write(p,x):
    with (R/p).open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
def verify(hashes):
    for p,h in hashes.items():assert (R/p).resolve().is_relative_to(R) and sha(p)==h,p
def frozen():
    b={}
    for label in ['preregistration','code_freeze']:
        p='data/metadata/E818_'+label+'.json';v=read(p);verify(v['bindings']);b.update(v['bindings']);b[p]=sha(p)
    reg=read('data/metadata/E818_preregistration.json');image(reg['image']);assert reg['prior_complete_visual_views']==reg['permitted_new_repeat_views']==1
    assert (R/reg['source_path']).stat().st_size==reg['source_bytes'] and sha(reg['source_path'])==reg['source_sha256']
    for x in read('data/metadata/E818_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(x['path']).read_bytes()).hexdigest()==x['sha256']
    return reg,b
def pre_view():
    from PIL import Image
    reg,b=frozen();r=reg['image'];manual=read('logs/source_history_lookups/E818_manual_history_v1.json')
    for p in ['results/E816/v1/observations/98_observation.json','results/E815/report_artifact_manifest.json','data/metadata/E817_exposure_log.json']:
        assert sha(p)==manual['evidence_hashes'][p];b[p]=sha(p)
    prior=read('results/E816/v1/observations/98_observation.json');assert prior['view_status']=='COMPLETE' and all(prior[k]==r[k] for k in r)
    ledger=read('data/metadata/E817_exposure_log.json')['combined_file_ledger'];assert ledger['distinct_successful_readings']==24 and ledger['view_events']==25 and ledger['truncated_unread']==[4]
    seal=read('results/E815/report_artifact_manifest.json');assert seal['hashes'][r['path']]==r['sha256']
    error=None
    try:
        if sha(r['path'])!=r['sha256'] or r['pixels'][0]*r['pixels'][1]>24000000:raise ValueError('image binding/pixel bound')
        with Image.open(R/r['path']) as im:
            if im.format!='PNG' or list(im.size)!=r['pixels']:raise ValueError('format/dimensions')
            im.verify()
        with Image.open(R/r['path']) as im:im.load()
        b[r['path']]=r['sha256']
    except (ValueError,OSError,SyntaxError) as e:error=repr(e)
    write(B+'/pre_view_audit.json',dict(utc=now(),ready=error is None,validation_error=error,image=r,bindings=b,one_prior_complete_visual_reading=True,new_views=0,new_rendering=False,full_PNG_decode=True))
    print(json.dumps(dict(ready=error is None,error=error)))
def guard(tag):
    g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'];return g
def final():
    reg,b=frozen();a=read(B+'/pre_view_audit.json');verify(a['bindings']);b.update(a['bindings']);g=guard('OP_E818_pre_view_v1');s=read(B+'/pre_view_supervisor.json');l=read(B+'/pre_view_launch.json')
    assert s['child_ended'] and not s['timeout'] and s['returncode']==0 and s['child_pid']==l['child_pid'] and s['parent_pid']==l['parent_pid']==g['worker_pid'] and l['utc']<=a['utc']<=s['utc']<=g['finished_utc']
    for label in ['stdout','stderr']:assert sha(s[label+'_raw']['path'])==s[label+'_raw']['sha256']
    folder=R/B/'observations';p1='NO_TABLE_READING';p2='NOT_READY';counts={};attempts=0
    if a['ready']:
        assert len(list(folder.glob('*_view_intent.json')))==len(list(folder.glob('*_observation.json')))==1
        v=read(B+'/observations/98_view_intent.json');o=read(B+'/observations/98_observation.json');assert all(v[k]==reg['image'][k] for k in reg['image']) and g['finished_utc']<=v['utc']<=o['utc'] and o['single_view_attested'] is True and o['tool']=='view_image original'
        gate=observation(o,reg['image']);p1=gate['P1'];counts=gate['confidence_counts'];attempts=1
        if o['view_status']=='COMPLETE':p2='ONE_KNOWN_DEVELOPMENT_REPEAT';assert not (folder/'stop.json').exists();last=o['utc']
        else:
            stop=read(B+'/observations/stop.json');assert stop['reason']=='INCOMPLETE_NO_RETRY' and stop['last_PDF_page']==98 and o['utc']<=stop['utc'];p2='PARTIAL';last=stop['utc']
        d=read(B+'/observations/table_decision.json');assert d['utc']>=last and d['P1']==p1 and d['P2']==p2 and d['P3']=='FULL_ENCODER_NOT_READY' and d['confidence_counts']==counts
    else:assert not folder.exists()
    for p in (R/B).rglob('*'):
        if p.is_file():b[p.relative_to(R).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
    for tag in ['E818_qualification_v1','E818_freeze_v1','OP_E818_pre_view_v1']:
        guard(tag)
        for suffix in ['.log','_guard.json']:
            p='logs/storage_resume_2026_10_03/'+tag+suffix;b[p]=sha(p)
    x=dict(utc=now(),P0='PASS_SCOPED_PROVENANCE',P1=p1,P2=p2,P3='FULL_ENCODER_NOT_READY',confidence_counts=counts,known_repeat_view_attempts=attempts,new_distinct_pages=0,source_path=reg['source_path'],source_sha256=reg['source_sha256'],one_semantic_observer=True,external_review=False,no_native_or_protected_body=True,bindings=b,checked_bindings=len(b));write(B+'/independent_audit.json',x);print(json.dumps({k:x[k] for k in ['P0','P1','P2','confidence_counts','checked_bindings']}))
if __name__=='__main__':pre_view() if sys.argv[1:]==['--pre-view'] else final() if not sys.argv[1:] else (_ for _ in ()).throw(ValueError('mode'))
