"""Prospective fixed 32-start control; no truth input or model refitting."""
from fractions import Fraction as F
from hashlib import sha256
import random
from tools.E223_shared_key_helpers import validate_request

def complete_key(k):
    if not isinstance(k,(list,tuple)) or len(k)!=23 or any(type(v)is not int for v in k) or set(k)!=set(range(23)):raise ValueError('complete literal23key')
    return list(k)

def extend_starts(request,baseline):
    validate_request(request)
    if len(request['streams'])!=4 or not isinstance(baseline,list) or len(baseline)!=4:raise ValueError('pooled request/four baseline starts')
    out=[complete_key(k) for k in baseline]
    for n in range(4,32):
        k=list(range(23));seed=int(sha256(('E225_start|'+request['request_id']+'|'+str(n)).encode()).hexdigest(),16);random.Random(seed).shuffle(k);out.append(k)
    return out

def hydrate_trial(z):
    out=dict(z);out['key']=complete_key(z['key'])
    if not isinstance(z['score'],list) or len(z['score'])!=2 or any(type(v)is not int for v in z['score']) or z['score'][1]<=0 or z['score'][0]<=0:raise ValueError('positive exact score')
    out['score']=F(*z['score']);out['trajectory']=[]
    if type(z['converged'])is not bool or not isinstance(z['trajectory'],list) or not z['trajectory']:raise ValueError('literal completed trajectory')
    for t in z['trajectory']:
        row=dict(t);row['key']=complete_key(t['key']);row['ratio']=F(*t['ratio']);out['trajectory'].append(row)
    return out

def select_trials(trials):
    if not isinstance(trials,list) or len(trials)!=32:raise ValueError('exact32trials')
    for z in trials:
        complete_key(z['key'])
        if isinstance(z['score'],bool) or not isinstance(z['score'],(int,F)) or z['score']<=0 or type(z['converged'])is not bool:raise ValueError('qualified exact scores/status')
    best=max(z['score'] for z in trials);chosen=min((j for j,z in enumerate(trials) if z['score']==best),key=lambda j:(tuple(trials[j]['key']),j))
    return dict(chosen_restart=chosen,selected_key=trials[chosen]['key'],selected_score=best,all_restarts_converged=all(z['converged'] for z in trials),proposal_evaluations=sum(len(z['trajectory'])*253 for z in trials),baseline_best_score=max(z['score'] for z in trials[:4]),expanded_score_not_below_baseline=best>=max(z['score'] for z in trials[:4]))

def job_specs(requests,baseline_paths,baseline_starts):
    if not isinstance(requests,list):raise ValueError('request list')
    out=[]
    for i,r in enumerate(requests):
        validate_request(r)
        if len(r['streams'])!=4:continue
        starts=extend_starts(r,baseline_starts[r['request_id']])
        for arm in ('MATCHING','OTHER_LANGUAGE'):
            ordinal=len(out);out.append(dict(job_ordinal=ordinal,request_index=i,request_id=r['request_id'],arm=arm,model_language=r['language'] if arm=='MATCHING' else ('EN' if r['language']=='LA' else 'LA'),partition=ordinal%8,initial_keys=starts,baseline_path=baseline_paths[i,arm]))
    return out
