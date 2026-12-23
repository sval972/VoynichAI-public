"""Independent opportunity counters, derivatives, rational recursion and summaries."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import exp,log,isclose
import sys,time,subprocess
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.E269_control_spec import encode
from tools.E267_control_spec import toy_training
from tools.verify_E267_conditional_historical_channel import extract,independently_enumerate
from tools.verify_E270_historical_surface_density import comparison,metrics
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks

CHANNELS=('OPPORTUNITY_POOL','OPPORTUNITY_POSITION')
PRIORS=('OPEN_M2','LEX90_M2_10')

def counters(rows,markers):
    groups={c:Counter() for c in ('POOL','START','INNER')};chosen={c:Counter() for c in groups};index={e:i for i,e in enumerate(markers)};events=0
    for r in rows:
        offset=0
        for role,e in extract(r):
            mask=tuple(i for i,m in enumerate(markers) if r['dipl'].startswith(m[1],offset))
            assert e==('LITERAL',r['dipl'][offset],r['dipl'][offset]) or index[e] in mask
            for ctx in ('POOL',role):
                groups[ctx][mask]+=1
                if e[0]=='MARKED':chosen[ctx][index[e]]+=1
            offset+=len(e[1]);events+=1
        assert offset==len(r['dipl'])
    stats={c:dict(mask_counts=[dict(marker_indices=list(m),opportunities=n) for m,n in sorted(groups[c].items())],chosen_marked_counts=[chosen[c][i] for i in range(len(markers))],total_choice_events=sum(groups[c].values())) for c in groups}
    return groups,stats,events

def derivatives(theta,groups,selected):
    n=len(theta);g=[theta[i]-selected[i] for i in range(n)];h=[[float(i==j) for j in range(n)] for i in range(n)];v=sum(t*t/2-s*t for t,s in zip(theta,selected))
    for mask,count in groups.items():
        if not mask:continue
        weights=[exp(theta[i]) for i in mask];den=1+sum(weights);probs=[w/den for w in weights];v+=count*log(den)
        for a,i in enumerate(mask):
            g[i]+=count*probs[a]
            for b,j in enumerate(mask):h[i][j]+=count*((probs[a] if a==b else 0)-probs[a]*probs[b])
    return v,np.array(g),np.array(h)

def verify_fit(model,rows,markers):
    markers=tuple(tuple(e) for e in markers);assert markers==tuple(tuple(e) for e in model['markers'])
    groups,stats,events=counters(rows,markers);assert model['training_statistics']==stats and model['training_events']==events
    assert model['variant']=='OPPORTUNITY_POSITION' and model['literal_reference_weight']==1 and model['NumPy_version']=='2.3.5'
    tracecount=maskcount=0;largest=0.;smallesteigen=float('inf')
    for ctx in ('POOL','START','INNER'):
        fit=model['fits'][ctx];theta=fit['theta'];assert fit['status']=='pass' and fit['ridge']==1 and fit['micro_resolution']==1000000
        v,g,h=derivatives(theta,groups[ctx],stats[ctx]['chosen_marked_counts']);res=float(np.max(np.abs(g))) if len(g) else 0.;eigen=float(np.linalg.eigvalsh(h).min()) if len(g) else 1.
        assert res<=1e-4 and isclose(res,fit['max_abs_gradient'],abs_tol=1e-7) and eigen>=1-1e-8
        largest=max(largest,res);smallesteigen=min(smallesteigen,eigen);maskcount+=len(groups[ctx])
        expected=[F(max(1,round(exp(t)*1000000)),1000000) for t in theta];assert encode(expected)==fit['weights']
        trace=fit['trace'];assert trace[0]['theta']==[0.]*len(theta) and trace[-1]['theta']==theta and len(trace)<=101
        for i,r in enumerate(trace):
            tracecount+=1;tv,tg,th=derivatives(r['theta'],groups[ctx],stats[ctx]['chosen_marked_counts']);tr=float(np.max(np.abs(tg))) if len(tg) else 0.
            assert r['iteration']==i and isclose(tv,r['objective'],rel_tol=1e-12,abs_tol=1e-7) and isclose(tr,r['max_abs_gradient'],abs_tol=1e-7)
            if i+1<len(trace):
                direction=np.linalg.solve(th,-tg);step=r['step'];assert step==2.**(-r['backtracks']) and 0<=r['backtracks']<=50
                trial=np.array(r['theta'])+step*direction;assert np.max(np.abs(trial-np.array(trace[i+1]['theta'])))<1e-7 and max(abs(x) for x in trace[i+1]['theta'])<=40
                nv=derivatives(trace[i+1]['theta'],groups[ctx],stats[ctx]['chosen_marked_counts'])[0];assert nv<=tv+1e-4*step*float(np.dot(tg,direction))+1.1e-7
        assert trace[-1]['max_abs_gradient']<=1e-5
    return dict(trace_points=tracecount,mask_sets=maskcount,largest_gradient=largest,smallest_Hessian_eigenvalue=smallesteigen)

def oracle(model,label):
    markers=[tuple(e) for e in model['markers']];weights={ctx:[F(*w) for w in fit['weights']] for ctx,fit in model['fits'].items()}
    @lru_cache(None)
    def choices(suffix,role):
        ids=[i for i,e in enumerate(markers) if suffix.startswith(e[1])];available=[('LITERAL',suffix[0],suffix[0])]+[markers[i] for i in ids]
        def normalized(ctx):
            ws=[F(1)]+[weights[ctx][i] for i in ids];den=sum(ws,F());return [w/den for w in ws]
        ps=normalized('POOL')
        if label=='OPPORTUNITY_POSITION':ps=[(p+q)/2 for p,q in zip(ps,normalized(role))]
        assert sum(ps,F())==1;return tuple(zip(available,ps))
    @lru_cache(None)
    def probability(raw,word):
        @lru_cache(None)
        def backward(i,j):
            if i==len(word):return F(j==len(raw))
            return sum((q*backward(i+len(e[1]),j+len(e[2])) for e,q in choices(word[i:],'START' if i==0 else 'INNER') if raw.startswith(e[2],j)),F())
        return backward(0,0)
    return choices,probability

def inverse(old,probability):
    candidates=[];masses={};lengths=Counter()
    for c in old['analysis']['candidates']:
        w=c['canonical'];q=probability(old['surface'],w);assert q>0;p=F(*c['source_prior']);masses[w]=p*q;candidates.append((w,q,p))
    z=sum(masses.values(),F());ranked=sorted(masses,key=lambda w:(-masses[w],w));mode=ranked[0] if ranked else None
    for w,m in masses.items():lengths[len(w)]+=m
    return dict(prior=old['prior'],positive_canonical_words=len(masses),evidence=z,supported=bool(z),mode=mode,max_word_posterior=masses[mode]/z if z else None,length_posterior={n:m/z for n,m in sorted(lengths.items())} if z else {},candidates=[dict(canonical=w,channel_probability=q,source_prior=p,joint_mass=masses[w],posterior=masses[w]/z) for w,q,p in candidates])

def summary(records,densities,old269,old270):
    im={};dm={}
    for channel in CHANNELS:
        im[channel]={};dm[channel]={}
        for prior in PRIORS:
            selected=[r for r in records if r['channel']==channel and r['prior']==prior];orig=[r for r in selected if r['kind']=='ORIGINAL'];altered=[r for r in selected if r['kind']=='ORDER_PERTURBED' and not r['identical_to_original']];sent=[r for r in selected if r['kind']=='SENTINEL']
            def high(r):return r['analysis']['max_word_posterior'] is not None and F(*r['analysis']['max_word_posterior'])>=F(99,100)
            im[channel][prior]=dict(original_cases=len(orig),original_exact=sum(r['truth']['exact_mode'] for r in orig),original_supported=sum(r['analysis']['supported'] for r in orig),truth_not_positive_candidate=sum(not r['truth']['positive_candidate'] for r in orig),original_wrong_with_posterior_ge_99pct=sum(high(r) and not r['truth']['exact_mode'] for r in orig),original_true_posterior_mean=sum(float(F(*r['truth']['posterior'])) for r in orig)/len(orig),perturbed_changed_supported=sum(r['analysis']['supported'] for r in altered),perturbed_changed_posterior_ge_99pct=sum(high(r) for r in altered),sentinel_supported=sum(r['analysis']['supported'] for r in sent))
            ds=[r for r in densities if r['channel']==channel and r['pair']==prior and r['kind']=='ORIGINAL'];finite=[r for r in ds if r['comparison']['comparison_status']=='FINITE']
            dm[channel][prior]=dict(original_cases=len(ds),finite_original_cases=len(finite),new_canonical=metrics(finite,'canonical'),RAW=metrics(finite,'RAW'),reused_old_canonical=old270['comparisons'][prior]['common_original_metrics']['canonical'])
    pos=dm['OPPORTUNITY_POSITION'];newbetter=all(v['finite_original_cases']==100 and all(v['new_canonical'][m]<v['reused_old_canonical'][m] for m in ('bits_per_surface','equal_page_bits_per_surface')) for v in pos.values());mix=pos['LEX90_M2_10'];rawbetter=mix['finite_original_cases']==100 and all(mix['new_canonical'][m]<mix['RAW'][m] for m in ('bits_per_surface','equal_page_bits_per_surface'))
    pred=dict(position_density_beats_old_heuristic_both_priors_token_and_page=newbetter,position_mixture_density_beats_RAW_token_and_page=rawbetter,position_mixture_exact_at_least_old_95=im['OPPORTUNITY_POSITION']['LEX90_M2_10']['original_exact']>=95)
    return dict(inverse_metrics=im,original_surface_density=dm,reused_E269_prior_metrics=old269['prior_metrics'],predictions=pred,joint_descriptive_pass=all(pred.values()),new_inverse_records=len(records),new_density_comparisons=len(densities),same_adaptive_pilot=True,annotated_path_supervision_not_hidden_key_learning=True,no_native_or_calibrated_confidence_claim=True)

if __name__=='__main__':
    addon=load("data/metadata/E271_audit_v2_registration.json");assert sha(__file__)==addon["verifier_sha256"];assert sha(addon["addendum"])==addon["addendum_sha256"];begin=time.perf_counter();o=Path('results/E271/v1');reg=load('data/metadata/E271_preregistration.json')
    for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
    q=subprocess.run([sys.executable,'-m','unittest','tests.test_opportunity_abbreviation_channel','tests.test_open_vocabulary_channel_decoder','tests.test_surface_density_comparison'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 79 tests' in q.stderr,(q.stdout,q.stderr)
    tm=load(o/'sourcefree_fits.json');verify_fit(tm,toy_training(),tm['markers']);expected=[];outputs=paths=0
    for label in CHANNELS:
        choices,probability=oracle(tm,label)
        for n in range(6):
            for seq in product('ab',repeat=n):
                word=''.join(seq);forms,count=independently_enumerate(choices,word);assert sum(forms.values(),F())==1;outputs+=len(forms);paths+=count
                for raw,p in forms.items():assert probability(raw,word)==p;expected.append(encode(dict(channel=label,canonical=word,surface=raw,probability=p)))
    key=lambda r:(r['channel'],r['canonical'],r['surface']);assert sorted(expected,key=key)==sorted(readgz(o/'sourcefree_probabilities.jsonl.gz'),key=key)
    assert load(o/'sourcefree_counts.json')==dict(canonical_model_cases=126,output_checks=outputs,action_paths=paths,conditional_mass_one=True)
    low,high=-40.,40.
    for i in range(100):
        mid=(low+high)/2
        if 10*exp(mid)/(1+exp(mid))-9+mid>0:high=mid
        else:low=mid
    root=(low+high)/2;theta=0.0
    for iteration in range(101):
        p=exp(theta)/(1+exp(theta));g=10*p-9+theta
        if abs(g)<=1e-5:break
        theta-=g/(1+10*p*(1-p))
    else:raise AssertionError("independent one-dimensional Newton cap")
    assert abs(theta-root)<=1e-5
    w=F(round(exp(theta)*1000000),1000000);new=w/(1+w);old=F(19,2024);control=load(o/'opportunity_control.json');assert control==encode(dict(eligible_marked=9,eligible_literal=1,unrelated_literal_words=1000,new_probability=new,old_probability=old,true_rate=F(9,10),weight_invariant=True)) and abs(new-F(9,10))<abs(old-F(9,10))
    source=readgz('data/processed/E013/v1/aligned_records.jsonl.gz');targets=readgz('results/E268/v1/selected_targets.jsonl.gz');oldinverse=readgz('results/E269/v1/inverse_records.jsonl.gz');olddensity=readgz('results/E270/v1/comparison_records.jsonl.gz');lookup={r['E269_inverse_index']:r for r in olddensity};oldmodels=[r for r in readgz('results/E267/v1/fold_models.jsonl.gz') if r['variant']=='FULL_POSITION'];newmodels=readgz(o/'fitted_models.jsonl.gz');out=[];ds=[];fits=[];candidatechecks=0
    for mr,nm in zip(oldmodels,newmodels):
        held=mr['fold'];assert nm['fold']==held and nm['fitting_source_indices']==mr['fitting_source_indices'];fits.append(verify_fit(nm['model'],[source[i] for i in mr['fitting_source_indices']],mr['model']['markers']));functions={label:oracle(nm['model'],label)[1] for label in CHANNELS}
        for index,r in enumerate(oldinverse):
            if r['fold']!=held:continue
            for label in CHANNELS:
                a=inverse(r,functions[label]);candidatechecks+=len(a['candidates']);truth=None
                if r['kind']=='ORIGINAL':
                    w=targets[r['target_index']]['original_reference']['dipl'];post={c['canonical']:c['posterior'] for c in a['candidates']};truth=dict(positive_candidate=w in post,exact_mode=a['mode']==w,posterior=post.get(w,F()))
                base={k:v for k,v in r.items() if k not in ('analysis','truth')};out.append(encode(dict(**base,E269_inverse_index=index,channel=label,analysis=a,truth=truth)))
                dd=lookup[index];dbase={k:v for k,v in dd.items() if k not in ('comparison','RAW_EOS_component')};ds.append(encode(dict(**dbase,channel=label,comparison=comparison(a['evidence'],F(*dd['comparison']['RAW_probability'])))))
        dump(o/'audit_progress.json',dict(fold=held,candidate_checks=candidatechecks,seconds=time.perf_counter()-begin));print(load(o/'audit_progress.json'),flush=True)
        if time.perf_counter()-begin>1200:dump(o/'independent_incomplete.json',dict(gates_not_scored=True,candidate_checks=candidatechecks));sys.exit(2)
    assert len(newmodels)==5 and len(out)==1200 and len(ds)==1200 and out==readgz(o/'inverse_records.jsonl.gz') and ds==readgz(o/'density_comparison_records.jsonl.gz')
    assert summary(out,ds,load('results/E269/v1/summary.json'),load('results/E270/v1/summary.json'))==load(o/'summary.json')
    previous=prior_checks();dump(o/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=79,sourcefree_canonical_model_cases=126,sourcefree_output_checks=outputs,sourcefree_action_paths=paths,unique_historical_fits=15,fit_checks=fits,exact_canonical_candidate_checks=candidatechecks,new_inverse_records=1200,new_density_comparisons=1200,all_opportunity_masks_choice_counts_derivatives_traces_Hessians_rounding_rational_probabilities_modes_lengths_truths_density_metrics_and_predictions_verified=True,same_adaptive_pilot=True,no_native_or_calibrated_confidence_claim=True,prior_unique_hash_checks=len(previous),seconds=time.perf_counter()-begin));print(load(o/'validation.json'))
