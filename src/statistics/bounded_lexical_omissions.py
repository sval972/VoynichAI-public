"""Necessary global lexical-omission bounds; no arbitrary outlier selection."""
import math
from collections import defaultdict

class _Cap(Exception):pass

def extend_with_omissions(words,dictionary,units,alphabet,L,seed,B,max_checks=5000000,max_word_steps=200000,max_rounds=64):
    if type(B) is not int or B<0 or type(L) is not int or L not in (1,2,4):raise ValueError('Nonnegative omission budget and qualified chunk bound')
    if not units or len(units)>64 or len(set(units))!=len(units) or any(type(u) is not int or u<0 for u in units):raise ValueError('Distinct bounded units')
    if not alphabet or len(set(alphabet))!=len(alphabet) or any(not isinstance(c,str) or len(c)!=1 for c in alphabet):raise ValueError('Literal alphabet')
    if any(type(n) is not int or n<1 for n in [max_checks,max_word_steps,max_rounds]):raise ValueError('Positive resource limits')
    if any(not w or len(w)>128 or not set(w)<=set(units) for w in words):raise ValueError('Bounded unit words')
    if len(dictionary)!=len(set(dictionary)) or any(not isinstance(w,str) or not w or len(w)>256 or not set(w)<=set(alphabet) for w in dictionary):raise ValueError('Literal finite resource')
    key=dict(seed)
    if len(key)!=len(seed) or not set(key)<=set(units) or len(set(key.values()))!=len(key) or any(not isinstance(v,str) or not 1<=len(v)<=L or not set(v)<=set(alphabet) for v in key.values()):raise ValueError('Injective seed')
    ws=sorted(set(tuple(w) for w in words));lex=set(dictionary);bylength=defaultdict(list)
    for i,w in enumerate(dictionary):bylength[len(w)].append((i,w))
    D=sum(len(alphabet)**j for j in range(1,L+1));trace=[];checks=0;steps=0
    def output(status,proof=None,reason=None):
        return dict(status=status,omission_budget=B,seed_bindings=seed,final_bindings=[[u,key[u]] for u in sorted(key)],native_word_types=[list(w) for w in ws],dictionary_types=len(dictionary),rounds=trace,proof=proof,stop_reason=reason,candidate_membership_checks=checks,word_steps=steps,domain_codewords=D,unconstrained_extension_count_for_current_map=math.perm(D-len(key),len(units)-len(key)) if D>=len(units) else 0,OTHER_class_blocks_singleton_force=True,not_all_word_fit_unless_complete_witness=True)
    if D<len(units):return output('MODEL_EXCLUDED',dict(kind='GLOBAL_CAPACITY',domain=D,inventory=len(units)))
    def tick():
        nonlocal checks
        if checks>=max_checks:raise _Cap('CHECK_CAP')
        checks+=1
    for ri in range(max_rounds):
        rd=dict(round_index=ri,prior_bindings=[[u,key[u]] for u in sorted(key)],fully_known_words=[],multiunknown_word_ids=[],unit_groups=[],known_misses=0,global_lower_bound=None,complete_round=False,forced_bindings=[],committed=False);trace.append(rd);one=defaultdict(list)
        try:
            for wi,w in enumerate(ws):
                if steps>=max_word_steps:raise _Cap('WORD_STEP_CAP')
                steps+=1;unknown=sorted(set(w)-set(key))
                if not unknown:
                    tick();raw=''.join(key[u] for u in w);present=raw in lex
                    rd['fully_known_words'].append(dict(native_word_id=wi,expanded=raw,in_dictionary=present));rd['known_misses']+=not present
                    if rd['known_misses']>B:return output('MODEL_EXCLUDED',dict(kind='KNOWN_MISSES_EXCEED_BUDGET',round_index=ri,known_misses=rd['known_misses'],budget=B))
                elif len(unknown)==1:one[unknown[0]].append(wi)
                else:rd['multiunknown_word_ids'].append(wi)
            for u,wids in sorted(one.items()):
                group=dict(unit=u,native_word_ids=wids,word_supports=[],support_frequencies=None,union_values=None,OTHER=None,minimum_misses=None,allowed_explicit_values=None,complete=False);rd['unit_groups'].append(group);frequencies=defaultdict(int)
                for wi in wids:
                    word=ws[wi];first=word.index(u);prefix=''.join(key[x] for x in word[:first]);offset=len(prefix);fixed=sum(len(key[x]) for x in word if x!=u);frequency=word.count(u);support={}
                    sr=dict(native_word_id=wi,supports=[],complete=False);group['word_supports'].append(sr)
                    for n in range(1,L+1):
                        for di,raw in bylength[fixed+frequency*n]:
                            tick()
                            if not raw.startswith(prefix):continue
                            value=raw[offset:offset+n]
                            if len(value)!=n or value in key.values():continue
                            if ''.join(value if x==u else key[x] for x in word)==raw:support[value]=di
                    sr['supports']=[dict(value=v,dictionary_word_id=support[v]) for v in sorted(support)];sr['complete']=True
                    for v in support:frequencies[v]+=1
                N=len(wids);other_size=D-len(key)-len(frequencies);assert other_size>=0
                minimum=N-max(frequencies.values(),default=0)
                group['support_frequencies']=[dict(value=v,words_supported=k,misses=N-k) for v,k in sorted(frequencies.items())]
                group['union_values']=sorted(frequencies);group['OTHER']=dict(size=other_size,local_misses=N,lower_bound_if_chosen=None,allowed=None)
                group['minimum_misses']=minimum;group['complete']=True
            LB=rd['known_misses']+sum(g['minimum_misses'] for g in rd['unit_groups']);rd['global_lower_bound']=LB;rd['complete_round']=True
            for g in rd['unit_groups']:
                other_base=LB-g['minimum_misses'];allowed=[]
                for f in g['support_frequencies']:
                    f['lower_bound_if_chosen']=other_base+f['misses'];f['allowed']=f['lower_bound_if_chosen']<=B
                    if f['allowed']:allowed.append(f['value'])
                g['allowed_explicit_values']=allowed;o=g['OTHER'];o['lower_bound_if_chosen']=other_base+o['local_misses'];o['allowed']=o['size']>0 and o['lower_bound_if_chosen']<=B
            if LB>B:return output('MODEL_EXCLUDED',dict(kind='GLOBAL_OMISSION_LOWER_BOUND',round_index=ri,lower_bound=LB,budget=B))
            forced=[[g['unit'],g['allowed_explicit_values'][0]] for g in rd['unit_groups'] if len(g['allowed_explicit_values'])==1 and not g['OTHER']['allowed']]
            rd['forced_bindings']=forced;byvalue=defaultdict(list)
            for u,v in forced:byvalue[v].append(u)
            collision=next(((v,owners) for v,owners in sorted(byvalue.items()) if len(owners)>1),None)
            if collision:return output('MODEL_EXCLUDED',dict(kind='FORCED_OWNERSHIP_COLLISION',round_index=ri,value=collision[0],units=collision[1]))
            if not forced:
                return output('PROPAGATION_STALLED' if any(not set(w)<=set(key) for w in ws) else 'COMPLETE_WITNESS')
            key.update(forced);rd['committed']=True
        except _Cap as e:return output('CENSORED',reason=str(e))
    return output('CENSORED',reason='ROUND_CAP')

