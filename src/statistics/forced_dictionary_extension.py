"""One-unknown-unit support propagation; preserves unresolved constraints."""
import math
from collections import defaultdict

class _Budget(Exception):pass

def extend_dictionary(words,dictionary,units,alphabet,L,seed,max_checks=5000000,max_word_steps=200000,max_rounds=64):
    if not units or len(units)>64 or len(set(units))!=len(units) or any(type(u) is not int or u<0 for u in units):raise ValueError('Distinct bounded unit inventory')
    if not alphabet or len(set(alphabet))!=len(alphabet) or any(not isinstance(c,str) or len(c)!=1 for c in alphabet):raise ValueError('Literal alphabet')
    if type(L) is not int or L not in (1,2,4) or any(type(n) is not int or n<1 for n in [max_checks,max_word_steps,max_rounds]):raise ValueError('Positive qualified limits')
    if any(not w or len(w)>128 or not set(w)<=set(units) for w in words):raise ValueError('Bounded literal unit words')
    if len(dictionary)!=len(set(dictionary)) or any(not isinstance(w,str) or not w or len(w)>256 or not set(w)<=set(alphabet) for w in dictionary):raise ValueError('Exact finite literal dictionary')
    key=dict(seed)
    if len(key)!=len(seed) or not set(key)<=set(units) or len(set(key.values()))!=len(key) or any(not isinstance(v,str) or not 1<=len(v)<=L or not set(v)<=set(alphabet) for v in key.values()):raise ValueError('Injective bounded seed')
    ws=sorted(set(tuple(w) for w in words));lex=set(dictionary);bylength=defaultdict(list)
    for i,w in enumerate(dictionary):bylength[len(w)].append((i,w))
    D=sum(len(alphabet)**j for j in range(1,L+1));trace=[];checks=0;steps=0
    def output(status,proof=None,reason=None):
        return dict(status=status,seed_bindings=seed,final_bindings=[[u,key[u]] for u in sorted(key)],native_word_types=[list(w) for w in ws],dictionary_types=len(dictionary),rounds=trace,proof=proof,stop_reason=reason,candidate_membership_checks=checks,word_steps=steps,domain_codewords=D,unconstrained_extension_count_for_current_map=math.perm(D-len(key),len(units)-len(key)) if D>=len(units) else 0,not_all_word_fit_unless_complete_witness=True)
    if D<len(units):return output('MODEL_EXCLUDED',dict(kind='GLOBAL_CAPACITY',domain=D,inventory=len(units)))
    def check():
        nonlocal checks
        if checks>=max_checks:raise _Budget('CHECK_CAP')
        checks+=1
    for ri in range(max_rounds):
        rd=dict(round_index=ri,prior_bindings=[[u,key[u]] for u in sorted(key)],fully_known_words=[],multiunknown_word_ids=[],unit_supports=[],complete_round=False,forced_bindings=[],committed=False);trace.append(rd);groups={};domains={}
        try:
            for wi,word in enumerate(ws):
                if steps>=max_word_steps:raise _Budget('WORD_STEP_CAP')
                steps+=1;unknown=sorted(set(word)-set(key))
                if not unknown:
                    check();raw=''.join(key[u] for u in word);present=raw in lex
                    rd['fully_known_words'].append(dict(native_word_id=wi,expanded=raw,in_dictionary=present))
                    if not present:return output('MODEL_EXCLUDED',dict(kind='FULLY_KNOWN_WORD_ABSENT',round_index=ri,native_word_id=wi,expanded=raw))
                elif len(unknown)>1:rd['multiunknown_word_ids'].append(wi)
                else:
                    u=unknown[0]
                    if u not in groups:
                        group=dict(unit=u,first_native_word_id=wi,initial_supports=[],initial_complete=False,filters=[],final_values=None)
                        groups[u]=group;rd['unit_supports'].append(group);values={}
                        first=word.index(u);prefix=''.join(key[x] for x in word[:first]);offset=len(prefix);fixed=sum(len(key[x]) for x in word if x!=u);frequency=word.count(u)
                        for n in range(1,L+1):
                            for lex_id,raw in bylength[fixed+frequency*n]:
                                check()
                                if not raw.startswith(prefix):continue
                                value=raw[offset:offset+n]
                                if len(value)!=n or value in key.values():continue
                                expanded=''.join(value if x==u else key[x] for x in word)
                                if expanded==raw:values[value]=lex_id
                        group['initial_supports']=[dict(value=v,dictionary_word_id=values[v]) for v in sorted(values)]
                        group['initial_complete']=True;domains[u]=set(values)
                    else:
                        group=groups[u];removed=[];f=dict(native_word_id=wi,removed_values=removed,complete=False);group['filters'].append(f)
                        for value in sorted(domains[u]):
                            check();raw=''.join(value if x==u else key[x] for x in word)
                            if raw not in lex:removed.append(value)
                        domains[u]-=set(removed);f['complete']=True
                    group['final_values']=sorted(domains[u])
                    if not domains[u]:return output('MODEL_EXCLUDED',dict(kind='EMPTY_ONE_UNIT_INTERSECTION',round_index=ri,unit=u))
            rd['complete_round']=True
            forced=[[u,next(iter(values))] for u,values in sorted(domains.items()) if len(values)==1]
            rd['forced_bindings']=forced
            byvalue=defaultdict(list)
            for u,v in forced:byvalue[v].append(u)
            clash=next(((v,owners) for v,owners in sorted(byvalue.items()) if len(owners)>1),None)
            if clash:return output('MODEL_EXCLUDED',dict(kind='FORCED_OWNERSHIP_COLLISION',round_index=ri,value=clash[0],units=clash[1]))
            if not forced:
                return output('PROPAGATION_STALLED' if any(not set(w)<=set(key) for w in ws) else 'COMPLETE_WITNESS')
            key.update(forced);rd['committed']=True
        except _Budget as e:return output('CENSORED',reason=str(e))
    return output('CENSORED',reason='ROUND_CAP')

