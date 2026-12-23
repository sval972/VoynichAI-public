"""Independent target comparison. Does not import producer model."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E811_reference import construct,check_derivation,matches_annotation,positionless,mutations
B='results/E811/v1';read=lambda p:json.loads((R/p).read_text());sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()

def main():
    bindings={}
    for label in ['preregistration','code_freeze']:
        p='data/metadata/E811_'+label+'.json';a=read(p);bindings[p]=sha(p)
        for p,h in a['bindings'].items():assert (R/p).resolve().is_relative_to(R) and sha(p)==h,p;bindings[p]=h
    for x in read('data/metadata/E811_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(x['path']).read_bytes()).hexdigest()==x['sha256']
    for tag in ['E811_qualification_v1','E811_freeze_v1','E811_run_v1']:
        g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
        for suffix in ['.log','_guard.json']:
            p='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[p]=sha(p)
    reg=read('data/metadata/E811_preregistration.json');out=read(B+'/derivations.json');targets=read('results/E810/v1/observations/transcription_decision.json');assert targets['two_independent_derivations_run'] is False
    assert len(reg['cases'])==len(out['cases'])==len(targets['fixed_cases'])==2
    assert [c['id'] for c in reg['cases']]==['M_e_r','M_o_r'] and out['new_source_views']==0
    rows=[];rejections=[];expected=[]
    for c,r,t in zip(reg['cases'],out['cases'],targets['fixed_cases']):
        assert c['id']==t['id'] and check_derivation(r,c);e=construct(c);assert matches_annotation(e,t) and matches_annotation(r['graph'],t);expected.append(e)
        for name,bad in mutations(r):assert not check_derivation(bad,c);rejections.append(dict(case=c['id'],mutation=name,rejected=True))
        rows.append(dict(id=c['id'],independently_constructed_graph=e,producer_matches=True,E810_target_matches=True,label_aliases_preserved=t['label_aliases'],source_spelling_uncertain=t['label_spelling_uncertain']))
    swapped=[matches_annotation(expected[j],targets['fixed_cases'][1-j]) for j in range(2)];assert swapped==[False,False]
    erasures=[positionless(g) for g in expected];assert erasures==out['position_erased'] and erasures[0]==erasures[1] and expected[0]!=expected[1]
    for p in (R/B).rglob('*'):
        if p.is_file():bindings[p.relative_to(R).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
    a=dict(utc=datetime.now(timezone.utc).isoformat(),P0='PASS_SCOPED_PROVENANCE',P1='TWO_KNOWN_SYMBOLIC_DERIVATIONS_VERIFIED',P2='QUALITATIVE_RELATIONAL_GRAPH_ONLY',P3='FULL_ENCODER_NOT_READY',cases=rows,mutations=rejections,mutations_rejected=len(rejections),swapped_targets_match=swapped,position_erasure_groups=1,original_graph_groups=2,position_erased_skeleton=erasures[0],new_source_views=0,raw_PNG_or_PDF_reads=0,native_or_holdout_reads=0,independent_code_not_independent_paleography=True,known_development_not_blind=True,bindings=bindings,checked_bindings=len(bindings))
    with (R/B/'independent_audit.json').open('x') as f:json.dump(a,f,indent=2);f.write('\n')
    print(json.dumps({k:a[k] for k in ['P0','P1','P3','mutations_rejected','checked_bindings']}))

if __name__=='__main__':main()
