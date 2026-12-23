"""Independent finite lexicon support/certificate replay; no propagator import."""
import math,collections

def verify_extension(words,dictionary,units,alphabet,L,seed,r):
    ws=sorted(set(tuple(w) for w in words));lex=set(dictionary);key=dict(seed);D=sum(len(alphabet)**j for j in range(1,L+1))
    assert r['native_word_types']==[list(w) for w in ws] and r['seed_bindings']==seed and r['dictionary_types']==len(dictionary) and r['domain_codewords']==D and r['not_all_word_fit_unless_complete_witness']
    lastdomains={};lastprior=None
    for ri,rd in enumerate(r['rounds']):
        assert rd['round_index']==ri and rd['prior_bindings']==[[u,key[u]] for u in sorted(key)]
        prior=dict(key);lastprior=prior;classified=[];domains={}
        for c in rd['fully_known_words']:
            wi=c['native_word_id'];w=ws[wi];assert set(w)<=set(prior);raw=''.join(prior[u] for u in w)
            assert c['expanded']==raw and c['in_dictionary']==(raw in lex);classified.append(wi)
        for wi in rd['multiunknown_word_ids']:
            assert len(set(ws[wi])-set(prior))>=2;classified.append(wi)
        for g in rd['unit_supports']:
            u=g['unit'];wi=g['first_native_word_id'];w=ws[wi];assert set(w)-set(prior)=={u} and u not in domains;classified.append(wi)
            fixed=sum(len(prior[x]) for x in w if x in prior);freq=w.count(u);offset=sum(len(prior[x]) for x in w[:w.index(u)]);expected={}
            for di,raw in enumerate(dictionary):
                remainder=len(raw)-fixed
                if remainder<=0 or remainder%freq:continue
                n=remainder//freq
                if not 1<=n<=L:continue
                value=raw[offset:offset+n]
                if len(value)!=n or value in prior.values() or not set(value)<=set(alphabet):continue
                if ''.join(value if x==u else prior[x] for x in w)==raw:expected[value]=di
            actual={c['value']:c['dictionary_word_id'] for c in g['initial_supports']}
            assert len(actual)==len(g['initial_supports']) and all(expected.get(v)==di for v,di in actual.items())
            if not g['initial_complete']:
                assert r['status']=='CENSORED' and not rd['complete_round'] and not rd['committed'] and not g['filters'] and g['final_values'] is None
                domains[u]=None;continue
            assert actual==expected
            current=set(actual)
            for f in g['filters']:
                wi=f['native_word_id'];w=ws[wi];assert set(w)-set(prior)=={u};classified.append(wi)
                removed={v for v in current if ''.join(v if x==u else prior[x] for x in w) not in lex}
                assert len(f['removed_values'])==len(set(f['removed_values']))
                if f['complete']:assert set(f['removed_values'])==removed;current-=removed
                else:assert r['status']=='CENSORED' and not rd['committed'] and set(f['removed_values'])<=removed
            assert g['final_values']==sorted(current);domains[u]=current
        assert len(classified)==len(set(classified)) and set(classified)<=set(range(len(ws)))
        if rd['complete_round']:
            assert set(classified)==set(range(len(ws))) and all(c['in_dictionary'] for c in rd['fully_known_words']) and all(v is not None and v for v in domains.values())
            forced=[[u,next(iter(v))] for u,v in sorted(domains.items()) if len(v)==1];assert rd['forced_bindings']==forced
            if rd['committed']:
                assert forced and len({v for u,v in forced})==len(forced) and not (set(v for u,v in forced)&set(prior.values()))
                key.update(forced)
        else:assert not rd['committed'] and rd['forced_bindings']==[]
        lastdomains=domains
    assert r['final_bindings']==[[u,key[u]] for u in sorted(key)] and len(set(key.values()))==len(key) and all(1<=len(v)<=L and set(v)<=set(alphabet) for v in key.values())
    assert r['unconstrained_extension_count_for_current_map']==(math.perm(D-len(key),len(units)-len(key)) if D>=len(units) else 0)
    status=r['status'];proof=r['proof']
    if status=='MODEL_EXCLUDED':
        assert proof and r['stop_reason'] is None
        if proof['kind']=='GLOBAL_CAPACITY':assert D<len(units) and proof['domain']==D and proof['inventory']==len(units) and not r['rounds']
        elif proof['kind']=='FULLY_KNOWN_WORD_ABSENT':
            wi=proof['native_word_id'];assert proof['round_index']==len(r['rounds'])-1 and set(ws[wi])<=set(lastprior)
            raw=''.join(lastprior[u] for u in ws[wi]);assert proof['expanded']==raw and raw not in lex
        elif proof['kind']=='EMPTY_ONE_UNIT_INTERSECTION':assert proof['round_index']==len(r['rounds'])-1 and lastdomains[proof['unit']]==set()
        elif proof['kind']=='FORCED_OWNERSHIP_COLLISION':
            assert proof['round_index']==len(r['rounds'])-1;owners=[u for u,dom in sorted(lastdomains.items()) if dom=={proof['value']}];assert len(owners)>1 and owners==proof['units']
        else:raise AssertionError('Unknown negative proof')
    elif status=='COMPLETE_WITNESS':
        assert D>=len(units) and proof is None and r['stop_reason'] is None
        assert all(set(w)<=set(key) and ''.join(key[u] for u in w) in lex for w in ws)
    elif status=='PROPAGATION_STALLED':
        assert D>=len(units) and proof is None and r['stop_reason'] is None and r['rounds'][-1]['complete_round'] and not r['rounds'][-1]['forced_bindings'] and any(not set(w)<=set(key) for w in ws)
    else:assert status=='CENSORED' and proof is None and r['stop_reason'] in ['CHECK_CAP','WORD_STEP_CAP','ROUND_CAP']
    return True

