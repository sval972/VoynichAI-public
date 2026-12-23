"""Separate PNG/provenance and record checks; no producer or historical inference."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E816_reference import selection,sequence,readiness
B='results/E816/v1'
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
now=lambda:datetime.now(timezone.utc).isoformat()
def write(p,x):
    with (R/p).open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
def verify(bindings):
    for p,h in bindings.items():assert (R/p).resolve().is_relative_to(R) and sha(p)==h,p
def frozen():
    bindings={}
    for label in ['preregistration','code_freeze']:
        p='data/metadata/E816_'+label+'.json';x=read(p);verify(x['bindings']);bindings.update(x['bindings']);bindings[p]=sha(p)
    reg=read('data/metadata/E816_preregistration.json');selection(reg['images'])
    assert (R/reg['source_path']).stat().st_size==reg['source_bytes'] and sha(reg['source_path'])==reg['source_sha256']
    for x in read('data/metadata/E816_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(x['path']).read_bytes()).hexdigest()==x['sha256']
    return reg,bindings
def pre_view():
    from PIL import Image
    reg,bindings=frozen();old=read('results/E815/v1/pre_view_audit.json');a=read('results/E815/v1/independent_audit.json');m=read('results/E815/report_artifact_manifest.json');history=read('logs/source_history_lookups/E816_manual_history_v1.json')
    for p in ['results/E815/v1/pre_view_audit.json','results/E815/v1/independent_audit.json','results/E815/report_artifact_manifest.json']:
        assert sha(p)==history['evidence_hashes'][p];bindings[p]=sha(p)
    assert old['ready'] and a['P0']=='PASS_SCOPED_PROVENANCE' and a['P2']=='PARTIAL' and a['pages_viewed']==[1,2,3,4] and a['unviewed_pages']==[r['PDF_page'] for r in reg['images']]
    error=None
    try:
        for r in reg['images']:
            assert [z for z in old['pages'] if z['PDF_page']==r['PDF_page']]==[r]
            if m['hashes'][r['path']]!=r['sha256'] or sha(r['path'])!=r['sha256']:raise ValueError('source PNG binding')
            if r['pixels'][0]*r['pixels'][1]>24000000:raise ValueError('pixel bound')
            with Image.open(R/r['path']) as im:
                if im.format!='PNG' or list(im.size)!=r['pixels']:raise ValueError('PNG format/dimensions')
                im.verify()
            with Image.open(R/r['path']) as im:im.load()
            bindings[r['path']]=r['sha256']
    except (ValueError,OSError,SyntaxError) as e:error=repr(e)
    write(B+'/pre_view_audit.json',dict(utc=now(),P0='PASS_SCOPED_PRE_VIEW_RECORDS',ready=error is None,validation_error=error,images=reg['images'],bindings=bindings,source_pixels_decoded=True,source_visual_views=0,prior_rendering_reused=True,no_new_rendering=True))
    print(json.dumps(dict(ready=error is None,pages=len(reg['images']),error=error)))
def guard(tag):
    x=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert x['worker_returncode']==0 and not x['stop_reason'] and not x['storage_events'];return x
def final():
    reg,bindings=frozen();a=read(B+'/pre_view_audit.json');verify(a['bindings']);bindings.update(a['bindings'])
    g=guard('OP_E816_pre_view_v1');s=read(B+'/pre_view_supervisor.json');l=read(B+'/pre_view_launch.json')
    assert s['child_ended'] and s['returncode']==0 and not s['timeout'] and s['child_pid']==l['child_pid'] and s['parent_pid']==l['parent_pid']==g['worker_pid'] and l['utc']<=a['utc']<=s['utc']<=g['finished_utc']
    for label in ['stdout','stderr']:assert sha(s[label+'_raw']['path'])==s[label+'_raw']['sha256']
    folder=R/B/'observations';obs=[];intents=[];p1='NOT_READY';p2='NOT_READY'
    if a['ready']:
        for r in reg['images']:
            p=folder/f"{r['PDF_page']:02}_observation.json"
            if not p.exists():break
            obs.append(json.loads(p.read_text(encoding='utf8')));intents.append(read(B+f"/observations/{r['PDF_page']:02}_view_intent.json"))
        assert len(list(folder.glob('*_observation.json')))==len(obs)==len(list(folder.glob('*_view_intent.json')))
        stop=read(B+'/observations/stop.json') if (folder/'stop.json').exists() else None
        p2=sequence(reg['images'],intents,obs,stop);assert g['finished_utc']<=intents[0]['utc']
        assert all(o.get('single_view_attested') is True and o.get('tool')=='view_image original' for o in obs)
        d=read(B+'/observations/readiness_decision.json');assert d['utc']>=(stop['utc'] if stop else obs[-1]['utc']) and d['P2']==p2 and d['P3']=='FULL_ENCODER_NOT_READY'
        p1=readiness(obs,d);assert d['P1']==p1
    else:assert not folder.exists()
    for p in (R/B).rglob('*'):
        if p.is_file():bindings[p.relative_to(R).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
    for tag in ['E816_qualification_v1','E816_freeze_v1','OP_E816_pre_view_v1']:
        guard(tag)
        for suffix in ['.log','_guard.json']:
            p='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[p]=sha(p)
    result=dict(utc=now(),P0='PASS_SCOPED_PROVENANCE',P1=p1,P2=p2,P3='FULL_ENCODER_NOT_READY',pages_attempted=[o['PDF_page'] for o in obs],complete_readings=[o['PDF_page'] for o in obs if o['view_status']=='COMPLETE'],unviewed_pages=[r['PDF_page'] for r in reg['images'] if r['PDF_page'] not in [o['PDF_page'] for o in obs]],prior_E815_stop_preserved=True,source_path=reg['source_path'],source_sha256=reg['source_sha256'],no_native_or_protected_body=True,external_semantic_review=False,bindings=bindings,checked_bindings=len(bindings))
    write(B+'/independent_audit.json',result);print(json.dumps({k:result[k] for k in ['P0','P1','P2','pages_attempted','checked_bindings']}))
if __name__=='__main__':pre_view() if sys.argv[1:]==['--pre-view'] else final() if not sys.argv[1:] else (_ for _ in ()).throw(ValueError('mode'))
