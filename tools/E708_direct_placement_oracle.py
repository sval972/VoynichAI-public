"""Independent Cartesian placement choices and direct literal equations."""
from itertools import product

def placements_and_maps(q,max_combinations=1000000):
    choices=[];rows={r['id']:r['units'] for r in q['rows']}
    for clue in q['clues']:
        options=[]
        for rid,units in rows.items():
            for fi,word in enumerate(clue['forms']):
                for start in range(len(units)-len(word)+1):
                    if clue.get('allowed_placements') is not None and not any(p['row_id']==rid and p['start']==start for p in clue['allowed_placements']):continue
                    pairs=list(zip(units[start:start+len(word)],word,strict=True));m=dict(pairs)
                    if any(m[u]!=v for u,v in pairs) or len(set(m.values()))!=len(m):continue
                    options.append((clue['id'],rid,start,start+len(word),fi,word))
        choices.append(options)
    count=1
    for options in choices:count*=len(options)
    if count>max_combinations:raise RuntimeError('Independent placement-product cap; no claim of completeness')
    maps={}
    for combo in product(*choices):
        if q['distinct_rows'] and len({a[1] for a in combo})!=len(combo):continue
        pairs=[(u,v) for cid,rid,start,end,fi,word in combo for u,v in zip(rows[rid][start:end],word,strict=True)];mapping=dict(pairs)
        if any(mapping[u]!=v for u,v in pairs) or len(set(mapping.values()))!=len(mapping):continue
        maps.setdefault(tuple(sorted(mapping.items())),set()).add(combo)
    return maps,count
