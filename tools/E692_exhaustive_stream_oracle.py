"""Independent full-map decoding and explicit boundary-bitmask enumeration."""
from itertools import product

def boundary_masks(text,words):
    if not text:return dict(count=0,boundary_witnesses=[])
    allowed=set(words);count=0;witnesses=[]
    for mask in range(1<<(len(text)-1)):
        cuts=[i+1 for i in range(len(text)-1) if mask&(1<<i)]+[len(text)];begin=0;valid=True
        for end in cuts:
            if text[begin:end] not in allowed:valid=False;break
            begin=end
        if valid:
            count+=1
            if len(witnesses)<2:witnesses.append(cuts)
    return dict(count=count,boundary_witnesses=witnesses)

def decoded(units,domains,assignment,eligible,gaps):
    alphabet=sorted(domains);mapping={u:domains[u][assignment[j]] for j,u in enumerate(alphabet)};chars=[];steps=[];memory=None;groups=[];pending=[];ends=set(gaps)|{len(units)}
    for i,u in enumerate(units):
        action=mapping[u];before=memory
        if action['kind']=='NULL':text=''
        elif action['kind']=='LITERAL':text=action['text'];memory=text[-1]
        else:
            if memory not in eligible:return None
            text=memory
        chars.append(text);pending.append(text);steps.append(dict(input_index=i,unit=u,domain_action_index=assignment[alphabet.index(u)],emitted_text=text,memory_before=before,memory_after=memory))
        if i+1 in ends:groups.append(''.join(pending));pending=[]
    return dict(text=''.join(chars),steps=steps,groups=groups,key=mapping)

def exhaustive(units,domains,words,eligible,distinct,gaps):
    alphabet=sorted(domains);results=[];cache={};assignments=0
    for assignment in product(*(range(len(domains[u])) for u in alphabet)):
        assignments+=1;values=[domains[u][assignment[j]]['text'] for j,u in enumerate(alphabet) if domains[u][assignment[j]]['kind']=='LITERAL']
        if distinct and len(values)!=len(set(values)):continue
        d=decoded(units,domains,assignment,set(eligible),gaps)
        if d is None:continue
        text=d['text']
        if text not in cache:cache[text]=boundary_masks(text,words)
        seg=cache[text]
        if not seg['count']:continue
        results.append(dict(assignment_indices=list(assignment),projected_text=text,segmentation_count=seg['count'],segmentation_witnesses=seg['boundary_witnesses'],action_certificate=d['steps'],observed_key=d['key'],aligned_gap_comparator=all(w in set(words) for w in d['groups']),aligned_group_words=d['groups'] if all(w in set(words) for w in d['groups']) else []))
    return dict(results=results,full_assignments=assignments,distinct_decoded_strings_evaluated=len(cache))

def check_result(question,result):
    oracle=exhaustive(question['units'],question['domains'],question['words'],question['eligible'],question['literal_values_distinct'],question['gap_positions']);expected={tuple(r['assignment_indices']):r for r in oracle['results']};actual={tuple(r['assignment_indices']):r for r in result['compatible_keys']};assert len(actual)==len(result['compatible_keys'])
    if result['status']=='COMPLETE':assert set(actual)==set(expected)
    else:assert result['status']=='CENSORED_NODE_LIMIT' and set(actual)<=set(expected) and result['key_status']==result['reading_status']=='UNRESOLVED_CENSORED' and result['unexplored_frontier_count']>0
    for key,r in actual.items():
        e=expected[key];assert r['projected_text']==e['projected_text'] and r['observed_key']==e['observed_key'] and r['action_certificate']==e['action_certificate'];assert r['segmentation']['count']==e['segmentation_count'];assert r['aligned_gap_comparator']==e['aligned_gap_comparator'] and r['aligned_group_words']==e['aligned_group_words']
        witnesses=r['segmentation']['boundary_witnesses'];assert len(witnesses)==min(2,e['segmentation_count']) and len({tuple(w) for w in witnesses})==len(witnesses)
        for cuts in witnesses:
            assert cuts and cuts[-1]==len(r['projected_text']) and cuts==sorted(set(cuts));begin=0
            for end in cuts:assert end>begin and r['projected_text'][begin:end] in question['words'];begin=end
    texts={r['projected_text'] for r in actual.values()};assert result['compatible_observed_maps']==len(actual) and result['distinct_projected_strings']==len(texts);assert result['aligned_compatible_maps']==sum(r['aligned_gap_comparator'] for r in actual.values())
    assert {r['projected_text'] for r in result['distinct_readings']}==texts
    for group in result['distinct_readings']:
        assert group['key_indices']==[i for i,r in enumerate(result['compatible_keys']) if r['projected_text']==group['projected_text']];assert group['segmentation_count']==result['compatible_keys'][group['key_indices'][0]]['segmentation']['count']
    if result['status']=='COMPLETE':
        assert result['key_status']==('NO_COMPATIBLE_OBSERVED_MAP' if not actual else 'UNIQUE_OBSERVED_MAP' if len(actual)==1 else 'MULTIPLE_OBSERVED_MAPS');assert result['reading_status']==('NO_READING' if not texts else 'UNIQUE_PROJECTED_STRING' if len(texts)==1 else 'MULTIPLE_PROJECTED_STRINGS')
    return oracle
