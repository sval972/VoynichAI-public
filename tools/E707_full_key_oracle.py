"""Independent full injections, decoded substrings and placement products."""
from itertools import permutations,product

def evaluate(request):
    units=sorted({u for r in request['rows'] for u in r['units']});answers={};fullkeys=set();assignments=set()
    for values in permutations(request['alphabet'],len(units)):
        key=dict(zip(units,values,strict=True));choices=[]
        for c in request['clues']:
            found=[];allowed=c.get('allowed_placements')
            for row in request['rows']:
                text=''.join(key[u] for u in row['units'])
                for fi,word in enumerate(c['forms']):
                    for start in range(len(text)-len(word)+1):
                        if allowed is not None and not any(p['row_id']==row['id'] and p['start']==start for p in allowed):continue
                        if text[start:start+len(word)]==word:found.append((c['id'],row['id'],start,start+len(word),fi,word))
            choices.append(found)
        byid={r['id']:r for r in request['rows']}
        for combo in product(*choices):
            if request['distinct_rows'] and len({p[1] for p in combo})!=len(combo):continue
            covered=set()
            for cid,rid,start,end,fi,text in combo:covered.update(byid[rid]['units'][start:end])
            partial=tuple((u,key[u]) for u in sorted(covered));answers.setdefault(partial,set()).add(combo);fullkeys.add(tuple(sorted(key.items())));assignments.add(combo)
    return answers,fullkeys,assignments

def normalize(result):
    return {tuple(sorted(r['mapping'].items())):{tuple((p['clue_id'],p['row_id'],p['start'],p['end'],p['form_index'],p['text']) for p in a) for a in r['assignments']} for r in result['partial_keys']}

def frontier_completions(request,result):
    """Every completed solution must be covered by a leaf or pending prefix."""
    expected,fullkeys,assignments=evaluate(request);covered=set()
    prefixes=[tuple((p['clue_id'],p['row_id'],p['start'],p['end'],p['form_index'],p['text']) for p in f['assignments']) for f in result['frontier']]
    for a in assignments:
        if any(a[:len(p)]==p for p in prefixes):covered.add(a)
    leaves=set().union(*normalize(result).values()) if result['partial_keys'] else set()
    assert leaves<=assignments and covered|leaves==assignments
    byid={r['id']:r for r in request['rows']}
    for f,prefix in zip(result['frontier'],prefixes,strict=True):
        assert f['next_clue_index']==len(prefix)
        reconstructed={}
        for cid,rid,start,end,fi,text in prefix:
            for u,ch in zip(byid[rid]['units'][start:end],text,strict=True):
                assert u not in reconstructed or reconstructed[u]==ch
                reconstructed[u]=ch
        assert reconstructed==f['mapping'] and len(set(reconstructed.values()))==len(reconstructed)
    return len(assignments)
