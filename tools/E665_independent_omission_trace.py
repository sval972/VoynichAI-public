"""Independent dictionary supports, OTHER-cardinality and omission-bound checks."""
import math,collections

def verify_omission_trace(words,dictionary,units,alphabet,L,seed,B,r):
    ws=sorted(set(tuple(w) for w in words));lex=set(dictionary);key=dict(seed);D=sum(len(alphabet)**j for j in range(1,L+1))
    assert r['seed_bindings']==seed and r['omission_budget']==B and r['native_word_types']==[list(w) for w in ws] and r['dictionary_types']==len(dictionary) and r['domain_codewords']==D and r['OTHER_class_blocks_singleton_force'] and r['not_all_word_fit_unless_complete_witness']
    lastprior=None;lastgroups={};lastb0=0
    for ri,rd in enumerate(r['rounds']):
        assert rd['round_index']==ri and rd['prior_bindings']==[[u,key[u]] for u in sorted(key)];prior=dict(key);lastprior=prior;classified=[]
        knownmisses=0
        for c in rd['fully_known_words']:
            wi=c['native_word_id'];w=ws[wi];assert set(w)<=set(prior);raw=''.join(prior[u] for u in w)
            assert c['expanded']==raw and c['in_dictionary']==(raw in lex);knownmisses+=raw not in lex;classified.append(wi)
        assert rd['known_misses']==knownmisses
        for wi in rd['multiunknown_word_ids']:assert len(set(ws[wi])-set(prior))>1;classified.append(wi)
        groups={}
        for g in rd['unit_groups']:
            u=g['unit'];assert u not in groups and u not in prior;wids=g['native_word_ids'];assert len(wids)==len(set(wids)) and all(set(ws[wi])-set(prior)=={u} for wi in wids)
            classified+=wids;freq=collections.Counter()
            for s in g['word_supports']:
                wi=s['native_word_id'];assert wi in wids;w=ws[wi];fixed=sum(len(prior[x]) for x in w if x in prior);repeats=w.count(u);offset=sum(len(prior[x]) for x in w[:w.index(u)]);expected={}
                for di,raw in enumerate(dictionary):
                    remainder=len(raw)-fixed
                    if remainder<=0 or remainder%repeats:continue
                    n=remainder//repeats
                    if not 1<=n<=L:continue
                    value=raw[offset:offset+n]
                    if len(value)==n and value not in prior.values() and set(value)<=set(alphabet) and ''.join(value if x==u else prior[x] for x in w)==raw:expected[value]=di
                actual={x['value']:x['dictionary_word_id'] for x in s['supports']};assert len(actual)==len(s['supports']) and all(expected.get(v)==di for v,di in actual.items())
                if s['complete']:assert actual==expected
                else:assert r['status']=='CENSORED' and not rd['complete_round'] and not rd['committed']
                freq.update(actual.keys())
            if g['complete']:
                assert [s['native_word_id'] for s in g['word_supports']]==wids and all(s['complete'] for s in g['word_supports'])
                N=len(wids);other=D-len(prior)-len(freq);minimum=N-max(freq.values(),default=0)
                assert other>=0 and g['union_values']==sorted(freq) and g['minimum_misses']==minimum
                assert [(f['value'],f['words_supported'],f['misses']) for f in g['support_frequencies']]==[(v,k,N-k) for v,k in sorted(freq.items())]
                assert g['OTHER']['size']==other and g['OTHER']['local_misses']==N
                groups[u]=dict(N=N,freq=freq,other=other,minimum=minimum,g=g)
            else:assert r['status']=='CENSORED' and not rd['complete_round'] and not rd['committed']
        assert len(classified)==len(set(classified)) and set(classified)<=set(range(len(ws)))
        if rd['complete_round']:
            assert set(classified)==set(range(len(ws))) and len(groups)==len(rd['unit_groups'])
            LB=knownmisses+sum(g['minimum'] for g in groups.values());assert rd['global_lower_bound']==LB;forced=[]
            for u,x in sorted(groups.items()):
                g=x['g'];otherbase=LB-x['minimum'];allowed=[]
                for f in g['support_frequencies']:
                    lower=otherbase+f['misses'];assert f['lower_bound_if_chosen']==lower and f['allowed']==(lower<=B)
                    if lower<=B:allowed.append(f['value'])
                otherlower=otherbase+x['N'];otherallowed=x['other']>0 and otherlower<=B
                assert g['allowed_explicit_values']==allowed and g['OTHER']['lower_bound_if_chosen']==otherlower and g['OTHER']['allowed']==otherallowed
                if len(allowed)==1 and not otherallowed:forced.append([u,allowed[0]])
            assert rd['forced_bindings']==([] if LB>B else forced)
            if rd['committed']:
                assert LB<=B and forced and len({v for u,v in forced})==len(forced) and not (set(v for u,v in forced)&set(prior.values()))
                key.update(forced)
        else:assert rd['forced_bindings']==[] and not rd['committed']
        lastgroups=groups;lastb0=knownmisses
    assert r['final_bindings']==[[u,key[u]] for u in sorted(key)] and set(key)<=set(units) and len(set(key.values()))==len(key) and all(1<=len(v)<=L and set(v)<=set(alphabet) for v in key.values())
    assert r['unconstrained_extension_count_for_current_map']==(math.perm(D-len(key),len(units)-len(key)) if D>=len(units) else 0)
    status=r['status'];proof=r['proof']
    if status=='MODEL_EXCLUDED':
        assert proof is not None and r['stop_reason'] is None
        if proof['kind']=='GLOBAL_CAPACITY':assert D<len(units) and not r['rounds'] and proof['domain']==D and proof['inventory']==len(units)
        elif proof['kind']=='KNOWN_MISSES_EXCEED_BUDGET':assert proof['round_index']==len(r['rounds'])-1 and proof['known_misses']==lastb0>B==proof['budget']
        elif proof['kind']=='GLOBAL_OMISSION_LOWER_BOUND':assert proof['round_index']==len(r['rounds'])-1 and proof['lower_bound']==r['rounds'][-1]['global_lower_bound']>B==proof['budget']
        elif proof['kind']=='FORCED_OWNERSHIP_COLLISION':
            owners=[u for u,g in sorted(lastgroups.items()) if g['g']['allowed_explicit_values']==[proof['value']] and not g['g']['OTHER']['allowed']]
            assert proof['units']==owners and len(owners)>1
        else:raise AssertionError('Unknown omission proof')
    elif status=='COMPLETE_WITNESS':
        assert D>=len(units) and proof is None and r['stop_reason'] is None and all(set(w)<=set(key) for w in ws)
        assert sum(''.join(key[u] for u in w) not in lex for w in ws)<=B
    elif status=='PROPAGATION_STALLED':
        assert D>=len(units) and proof is None and r['stop_reason'] is None and any(not set(w)<=set(key) for w in ws) and r['rounds'][-1]['complete_round'] and not r['rounds'][-1]['forced_bindings']
    else:assert status=='CENSORED' and proof is None and r['stop_reason'] in ['CHECK_CAP','WORD_STEP_CAP','ROUND_CAP']
    return True

