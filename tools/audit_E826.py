"""Independent fixed reused-PNG and repeated annotation provenance checks."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E826_reference import selection,sequence,forms
B='results/E826/v1'
read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
now=lambda:datetime.now(timezone.utc).isoformat()

def write(p,x):
    with (R/p).open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')

def frozen():
    bindings={}
    for label in ['preregistration','code_freeze']:
        p='data/metadata/E826_'+label+'.json';x=read(p);bindings[p]=sha(p)
        for q,h in x['bindings'].items():
            if not (R/q).resolve().is_relative_to(R) or sha(q)!=h:raise ValueError(q)
            bindings[q]=h
    reg=read('data/metadata/E826_preregistration.json');selection(reg['images'])
    assert sha(reg['source_path'])==reg['source_sha256']
    for x in read('data/metadata/E826_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(x['path']).read_bytes()).hexdigest()==x['sha256']
    return reg,bindings

def pre_view():
    from PIL import Image
    reg,bindings=frozen()
    for r in reg['images']:
        origin=reg['origin_scopes'][str(r['PDF_page'])];old=read(f'results/{origin}/v1/pre_view_audit.json');assert old['ready']
        assert [z for z in old['pages'] if z['PDF_page']==r['PDF_page']]==[r]
        o=read(f'results/{origin}/v1/observations/{r['PDF_page']:02}_observation.json')
        a=read(f'results/{origin}/v1/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['source_sha256']==reg['source_sha256']
        assert o['view_status']=='COMPLETE' and all(o[k]==r[k] for k in r) and sha(r['path'])==r['sha256']
        with Image.open(R/r['path']) as im:assert im.format=='PNG' and list(im.size)==r['pixels'];im.verify()
        with Image.open(R/r['path']) as im:im.load()
    write(B+'/pre_view_audit.json',dict(utc=now(),status='PASS_SCOPED_REUSED_PNG_RECORDS',ready=True,images=reg['images'],bindings=bindings,views=0,full_decode=True,no_rendering=True))
    print(json.dumps(dict(ready=True,pages=len(reg['images']),all_repeats=True)))

def final():
    reg,bindings=frozen();a=read(B+'/pre_view_audit.json');assert a['ready']
    g=read('logs/storage_resume_2026_10_03/OP_E826_pre_view_v1_guard.json');s=read(B+'/pre_view_supervisor.json');l=read(B+'/pre_view_launch.json')
    assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
    assert s['child_ended'] and s['returncode']==0 and not s['timeout'] and s['child_pid']==l['child_pid'] and s['parent_pid']==l['parent_pid']==g['worker_pid'] and l['utc']<=a['utc']<=s['utc']<=g['finished_utc']
    for label in ['stdout','stderr']:assert sha(s[label+'_raw']['path'])==s[label+'_raw']['sha256']
    folder=R/B/'observations';obs=[];intents=[]
    for r in reg['images']:
        p=folder/('%02d_observation.json'%r['PDF_page'])
        if not p.exists():break
        obs.append(json.loads(p.read_text(encoding='utf8')));intents.append(read(B+'/observations/%02d_view_intent.json'%r['PDF_page']))
    assert len(list(folder.glob('*_observation.json')))==len(obs)==len(list(folder.glob('*_view_intent.json')))
    stop=read(B+'/observations/stop.json') if (folder/'stop.json').exists() else None
    p2=sequence(reg['images'],intents,obs,stop);assert g['finished_utc']<=intents[0]['utc']
    assert all(o['single_view_attested'] is True and o['tool']=='view_image original' for o in obs)
    decision=read(B+'/observations/form_decision.json');assert decision['P2']==p2 and decision['utc']>=(stop['utc'] if stop else obs[-1]['utc']) and decision['two_independent_derivations_run'] is False
    p1,anchors=forms(obs,decision);assert decision['P1']==p1
    for p,h in a['bindings'].items():assert sha(p)==h;bindings[p]=h
    for p in (R/B).rglob('*'):
        if p.is_file():bindings[p.relative_to(R).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
    for tag in ['E826_qualification_v1','E826_freeze_v1','OP_E826_pre_view_v1']:
        x=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert x['worker_returncode']==0 and not x['stop_reason'] and not x['storage_events']
        for suffix in ['.log','_guard.json']:
            p='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[p]=sha(p)
    write(B+'/independent_audit.json',dict(utc=now(),P0='PASS_SCOPED_PROVENANCE',P1=p1,form_anchors=anchors,P2=p2,P3='FULL_PHYSICAL_ENCODER_NOT_READY',pages_viewed=[o['PDF_page'] for o in obs],repeat_events=len(obs),new_distinct_pages=0,external_semantic_review=False,bindings=bindings,checked_bindings=len(bindings)))
    print(json.dumps(dict(P0='PASS_SCOPED_PROVENANCE',P2=p2,repeat_events=len(obs),checked_bindings=len(bindings))))

if __name__=='__main__':pre_view() if sys.argv[1:]==['--pre-view'] else final() if not sys.argv[1:] else (_ for _ in ()).throw(ValueError('mode'))
