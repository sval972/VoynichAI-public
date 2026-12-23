"""Independent source pass and arithmetic replay; no new fit or rescue."""
import sys,time,math
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1151_io import *
from tools.E1151_oracle import project,evaluate,score
from tools.E1124_line_oracle import LineOracle
from tools.E1149_oracle import TiltOracle
from tools.audit_E1141 import near_tree,quantile
from src.statistics.noninitial_transport import MODELS

def main():
    start=time.monotonic();p,a=authorize();out='results/E1151/v1';complete=load(f'{out}/complete.json');assert not complete['outcome'].startswith('UNASSESSABLE');check(load('results/E1151/production_output_freeze.json')['bindings']);bundles=models();split=load('data/metadata/folio_split.json');configs=[];lines=0;groups=0;factors=0;maxline=0.;maxgroup=0.
    try:
        for vi,view in enumerate(('ZL_EVA','IT_EVA')):
            folds=bundles[view];alphabet=folds[0]['global_snapshot']['alphabet']
            with read_pass(out,'auditor',view,p,a) as stream:rows=project(stream,p,split,alphabet)
            assert rows==gz(f'{out}/{view}/projected.json.gz');bygroup={g:[] for g in p['groups']};laws={f['fold']:{'FULL_PROFILE':{c:LineOracle(f['profiles'][c]) for c in ('A','B')},'EMISSION_MAIN_EFFECT':{c:TiltOracle(f['global_snapshot'],f['bias_fits'][c]) for c in ('A','B')}} for f in folds}
            for r in rows:
                z=gz(f'{out}/{view}/prediction_{r["source_index"]}.json.gz');assert all(z[k]==v for k,v in r.items());components={}
                for f in folds:
                    j=f['fold'];components[str(j)]={}
                    for m in MODELS:
                        components[str(j)][m]={}
                        for c in ('A','B'):
                            lp=score(laws[j][m][c],f['kernels']['models'][m][c],r['tail'],r['K'])['conditional_tail_log_probability'];d=abs(lp-z['component_log_probabilities'][str(j)][m][c]);assert d<=1e-8;maxline=max(maxline,d);components[str(j)][m][c]=lp;factors+=len(r['tail'])+1
                bygroup[r['group']].append(dict(**r,component_log_probabilities=components));lines+=1
                if lines%25==0:assert time.monotonic()-start<p['audit_seconds']
            gs=[]
            for g,rs in sorted(bygroup.items()):
                expected=evaluate(rs,folds);z=load(f'{out}/{view}/group_{g}.json');assert z['source_indices']==[r['source_index'] for r in rs] and z['observed_glyphs']==sum(r['observed_glyphs'] for r in rs) and z['lines']==len(rs);near_tree(expected,{k:z[k] for k in expected});maxgroup=max(maxgroup,abs(expected['gain_bits']-z['gain_bits']));gs.append(dict(group=g,gain_bits=expected['gain_bits'],observed_glyphs=z['observed_glyphs']));groups+=1
            b=load(f'{out}/{view}/bootstrap.json');ix=np.random.Generator(np.random.PCG64(1151000+vi)).integers(0,len(gs),size=(2000,len(gs)));assert ix.tolist()==b['indices'];vs=[g['gain_bits']/g['observed_glyphs'] for g in gs];ds=[math.fsum(vs[i] for i in row)/len(gs) for row in ix];assert max(abs(x-y) for x,y in zip(ds,b['draws']))<=1e-10
            s=dict(mean=math.fsum(vs)/len(gs),low=quantile(ds,.025),high=quantile(ds,.975),negative_groups=sum(v<0 for v in vs),pooled_bits_per_observed_glyph=math.fsum(g['gain_bits'] for g in gs)/sum(g['observed_glyphs'] for g in gs));near_tree(s,b['summary']);near_tree(s,load(f'{out}/{view}/summary.json')['summary']);configs.append(s);print(view,'audited',lines,round(time.monotonic()-start,2),flush=True)
        outcome='CONTEXT_ADVANTAGE_IN_NONINITIAL_RECORDS' if all(s['mean']>.005 and s['low']>0 for s in configs) else 'EMISSION_ADVANTAGE_IN_NONINITIAL_RECORDS' if all(s['mean']<-.005 and s['high']<0 for s in configs) else 'UNRESOLVED_IN_NONINITIAL_RECORDS';summary=load(f'{out}/summary.json');assert outcome==summary['outcome'];near_tree(configs,summary['configurations']);assert time.monotonic()-start<p['audit_seconds'];write('results/E1151/audit.json',dict(audit='PASS',outcome=outcome,seconds=time.monotonic()-start,lines=lines,groups=groups,event_factors_including_arrivals=factors,max_line_residual=maxline,max_group_residual=maxgroup,newfit=False,all_four_passes_consumed=True));print('E1151auditPASS',outcome,flush=True)
    except BaseException as e:
        write('results/E1151/original_audit_failure.json',dict(type=type(e).__name__,message=str(e),original_partial=True,all_unused_source_passes_retired=True));raise
if __name__=='__main__':main()
