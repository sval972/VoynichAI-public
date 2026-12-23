"""Exact literal-crib association under a supplied injective alphabet model."""

def validate(request):
    alphabet=request['alphabet'];rows=request['rows'];clues=request['clues']
    if not alphabet or len(set(alphabet))!=len(alphabet) or any(not isinstance(x,str) or len(x)!=1 for x in alphabet):raise ValueError('Distinct single-codepoint alphabet required')
    if not rows or len({r['id'] for r in rows})!=len(rows):raise ValueError('Distinct nonempty rows required')
    for row in rows:
        if not isinstance(row['id'],str) or not row['id'] or not row['units'] or any(not isinstance(u,str) or not u for u in row['units']):raise ValueError('Opaque units/row IDs required')
    if len({u for r in rows for u in r['units']})>len(alphabet):raise ValueError('Observed units exceed injective alphabet')
    if not clues or len({c['id'] for c in clues})!=len(clues):raise ValueError('Distinct nonempty clues required')
    byid={r['id']:r for r in rows}
    for c in clues:
        if not isinstance(c['id'],str) or not c['id'] or not c['forms'] or any(not isinstance(w,str) or not w or any(ch not in alphabet for ch in w) for w in c['forms']):raise ValueError('Supported nonempty forms required')
        if c.get('allowed_placements') is not None:
            seen=set()
            for p in c['allowed_placements']:
                pair=(p['row_id'],p['start'])
                if p['row_id'] not in byid or type(p['start']) is not int or not 0<=p['start']<len(byid[p['row_id']]['units']) or pair in seen:raise ValueError('Invalid or duplicate placement')
                seen.add(pair)
    if type(request['distinct_rows']) is not bool:raise ValueError('Explicit distinct-row assumption required')

def unify(a,b):
    merged=dict(a);inverse={v:k for k,v in a.items()}
    for u,ch in b.items():
        if u in merged and merged[u]!=ch:return None
        if ch in inverse and inverse[ch]!=u:return None
        merged[u]=ch;inverse[ch]=u
    return merged

def option_lists(request):
    rows=request['rows'];options=[]
    for c in request['clues']:
        allowed=None if c.get('allowed_placements') is None else {(p['row_id'],p['start']) for p in c['allowed_placements']}
        choices=[]
        for row in rows:
            units=row['units']
            for start in range(len(units)):
                if allowed is not None and (row['id'],start) not in allowed:continue
                for fi,word in enumerate(c['forms']):
                    if start+len(word)>len(units):continue
                    mapping={};valid=True
                    for u,ch in zip(units[start:start+len(word)],word,strict=True):
                        mapping2=unify(mapping,{u:ch})
                        if mapping2 is None:valid=False;break
                        mapping=mapping2
                    if valid:choices.append(dict(clue_id=c['id'],row_id=row['id'],start=start,end=start+len(word),form_index=fi,text=word,mapping=mapping))
        options.append(choices)
    return options

def assignment_key(a):return tuple((x['clue_id'],x['row_id'],x['start'],x['end'],x['form_index'],x['text']) for x in a)

def solve_crib_associations(request,max_nodes=100000):
    validate(request)
    if type(max_nodes) is not int or max_nodes<0:raise ValueError('Nonnegative integer cap required')
    options=option_lists(request);stack=[(0,{},[])];nodes=0;solutions={}
    while stack and nodes<max_nodes:
        depth,mapping,assignments=stack.pop();nodes+=1
        if depth==len(options):
            key=tuple(sorted(mapping.items()));solutions.setdefault(key,{})[assignment_key(assignments)]=assignments;continue
        occupied={a['row_id'] for a in assignments}
        for o in reversed(options[depth]):
            if request['distinct_rows'] and o['row_id'] in occupied:continue
            merged=unify(mapping,o['mapping'])
            if merged is None:continue
            a={k:v for k,v in o.items() if k!='mapping'}
            stack.append((depth+1,merged,assignments+[a]))
    complete=not stack
    records=[dict(mapping=dict(k),assignments=[v[a] for a in sorted(v)]) for k,v in sorted(solutions.items())]
    return dict(status='COMPLETE' if complete else 'CENSORED_NODE_LIMIT',nodes=nodes,partial_keys=records,found_partial_maps=len(records),found_assignment_count=sum(len(r['assignments']) for r in records),frontier=[dict(next_clue_index=d,mapping=dict(sorted(m.items())),assignments=a) for d,m,a in stack],key_statement=('COMPATIBLE_PARTIAL_MAPS_NOT_DISTINCT_COMPLETION_COUNT' if records else 'NO_COMPATIBLE_COMPLETION') if complete else 'UNRESOLVED',uncovered_units_not_filled=True,word_boundaries_not_asserted=True,semantic_truth_not_asserted=True)
