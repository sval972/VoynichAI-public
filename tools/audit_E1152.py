import sys,time,math
from pathlib import Path
from collections import Counter
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1152_io import *
from tools.E1150_oracle import score
from tools.E1124_line_oracle import LineOracle
from tools.E1149_oracle import TiltOracle
from tools.E1142_profile_oracle import integrated
from tools.E1144_oracle import count_log
from tools.audit_E1141 import near_tree,quantile
from src.statistics.noninitial_transport import MODELS

def independent_frame(rows,members,s,split):
    P=('uncertain-split-v1','uncertain-join-v1');d={};n=0
    for i,r in enumerate(rows):
        n+=1;assert r['split']==split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
        if r['view'] in ('ZL|'+P[0],'ZL|'+P[1]):
            key=r['view'],r['locus_id'];assert key not in d;d[key]=(i,r)
    matched=members['ZL|'+P[0]+'|spacing_matched'];assert matched==members['ZL|'+P[1]+'|spacing_matched'];selected=[];excluded=[]
    for locus in matched:
        a,b=[d['ZL|'+p,locus] for p in P];ra,rb=a[1],b[1];g=ra['folio_group'];assert g==rb['folio_group'] and ra['page']==rb['page'] and ''.join(ra['tokens'])==''.join(rb['tokens']);reason=None
        if g not in s['group_folds']:reason='GROUP_OUTSIDE_ORIGINAL_QUERY_FRAME'
        elif ra['tokens']==rb['tokens']:reason='IDENTICAL_TOKENIZATION'
        if reason:excluded.append(dict(locus=locus,group=g,reason=reason,source_indices=[a[0],b[0]]));continue
        f=s['group_folds'][g];assert g not in s['fit_groups'][str(f)]
        for _,r in (a,b):assert 3<=len(r['tokens'])<=64 and all(w and set(w)<=set(s['alphabet']) for w in r['tokens'])
        selected.append(dict(locus=locus,group=g,page=ra['page'],fold=f,policies={p:dict(source_index=i,tokens=r['tokens']) for p,(i,r) in zip(P,(a,b))}))
    counts=Counter(r['group'] for r in selected);folds=sorted(set(r['fold'] for r in selected));ready=dict(source_records=n,matched=len(matched),variable_pairs=len(selected),groups=len(counts),folds=folds,group_lines=dict(sorted(counts.items())),ready=len(selected)>=100 and len(counts)>=10 and len(folds)>=3);return selected,excluded,ready

def main():
    start=time.monotonic();verify();out='results/E1152/v1';complete=load(f'{out}/complete.json')
    for p,h in load('results/E1152/production_output_freeze.json')['bindings'].items():assert sha(p)==h,p
    selected,excluded,ready=independent_frame(records(),load(MEMBERS),scope(),load('data/metadata/folio_split.json'));near_tree(dict(selected=selected,excluded=excluded,readiness=ready),gz(f'{out}/frame.json.gz'));done=0;maxline=0.;maxgroup=0.;summaries=[];factors=0
    if not ready['ready']:outcome='UNASSESSABLE_SUPPORT'
    else:
        bundle=models()['ZL_EVA'];laws={j:{'FULL_PROFILE':{c:LineOracle(f['profiles'][c]) for c in ('A','B')},'EMISSION_MAIN_EFFECT':{c:TiltOracle(f['global_snapshot'],f['bias_fits'][c]) for c in ('A','B')}} for j,f in enumerate(bundle)}
        for policy in ('uncertain-split-v1','uncertain-join-v1'):
            by={}
            for r in selected:
                f=bundle[r['fold']];ws=r['policies'][policy]['tokens'];tail=' '.join(ws[1:]);K=len(ws);n=sum(len(w) for w in ws[1:]);z=gz(f'{out}/{policy}/prediction_{r["policies"][policy]["source_index"]}.json.gz');assert z['K']==K and z['tail']==tail and z['observed_glyphs']==n and z['fold']==r['fold'] and z['locus']==r['locus'] and z['group']==r['group'] and z['page']==r['page'];components={m:{} for m in MODELS}
                for m in MODELS:
                    for c in ('A','B'):
                        lp=score(laws[r['fold']][m][c],f['kernels']['models'][m][c],tail,K)['conditional_tail_log_probability'];delta=abs(lp-z['component_log_probabilities'][m][c]);assert delta<=1e-8;maxline=max(maxline,delta);components[m][c]=lp;factors+=len(tail)+1
                by.setdefault(r['group'],[]).append(dict(K=K,observed_glyphs=n,source_index=z['source_index'],fold=r['fold'],component_log_probabilities=components));done+=1
                if done%25==0:assert time.monotonic()-start<900
            gs=[]
            for g,rs in sorted(by.items()):
                f=bundle[rs[0]['fold']];common=count_log([r['K'] for r in rs],f['mu']);lps={m:common+integrated([r['component_log_probabilities'][m] for r in rs],f['prior_A'])['GROUP_STYLE'] for m in MODELS};gain=(lps[MODELS[0]]-lps[MODELS[1]])/math.log(2);z=load(f'{out}/{policy}/group_{g}.json');assert z['source_indices']==[r['source_index'] for r in rs] and z['lines']==len(rs) and z['observed_glyphs']==sum(r['observed_glyphs'] for r in rs);near_tree(lps,z['full_observed_record_log_probabilities']);assert abs(common-z['common_count_log_probability'])<=1e-8 and abs(gain-z['gain_bits'])<=1e-8;maxgroup=max(maxgroup,abs(gain-z['gain_bits']));gs.append(dict(gain_bits=gain,observed_glyphs=z['observed_glyphs']))
            b=load(f'{out}/{policy}/bootstrap.json');ix=np.random.Generator(np.random.PCG64(1152000)).integers(0,len(gs),size=(2000,len(gs)));assert ix.tolist()==b['indices'];vs=[g['gain_bits']/g['observed_glyphs'] for g in gs];draws=[math.fsum(vs[i] for i in row)/len(gs) for row in ix];assert max(abs(x-y) for x,y in zip(draws,b['draws']))<=1e-10;s=dict(mean=math.fsum(vs)/len(gs),low=quantile(draws,.025),high=quantile(draws,.975),negative_groups=sum(v<0 for v in vs),pooled_bits_per_observed_glyph=math.fsum(g['gain_bits'] for g in gs)/sum(g['observed_glyphs'] for g in gs));near_tree(s,b['summary']);summaries.append(dict(policy=policy,summary=s,lines=len(selected),groups=len(gs),observed_glyphs=sum(g['observed_glyphs'] for g in gs)));print('audit',policy,done,flush=True)
        ss=[x['summary'] for x in summaries];outcome='CONTEXT_ROBUST_TO_SPLIT_JOIN' if all(s['mean']>.005 and s['low']>0 for s in ss) else 'EMISSION_ADVANTAGE_BOTH_POLICIES' if all(s['mean']<-.005 and s['high']<0 for s in ss) else 'ROBUSTNESS_CRITERION_NOT_MET'
    summary=load(f'{out}/summary.json');assert outcome==summary['outcome'];near_tree(summaries,summary['policies']);write('results/E1152/audit.json',dict(audit='PASS',outcome=outcome,seconds=time.monotonic()-start,lines=done,frame_selected=len(selected),frame_excluded=len(excluded),source_decompression_passes=1,event_factors_including_arrivals=factors,max_line_residual=maxline,max_group_residual=maxgroup));print('E1152auditPASS',outcome,flush=True)
if __name__=='__main__':main()
