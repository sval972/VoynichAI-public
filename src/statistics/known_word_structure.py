"""Literal training-word connectivity and a frozen earliest-overlap sampler."""

def structure(rows, max_units, seed_word, target_words=4, active_cap=8):
    if type(max_units) is not int or max_units<2 or type(target_words) is not int or target_words<1 or type(active_cap) is not int or active_cap<1:raise ValueError('Positive bounded structural controls required')
    eligible=[];seen=set()
    for row in rows:
        if row['literal_word'] not in seen and 2<=len(row['units'])<=max_units and row['letter_leading']:
            seen.add(row['literal_word']);eligible.append(row)
    seeds=[row for row in eligible if row['literal_word']==seed_word]
    if len(seeds)!=1:raise ValueError('Exact fixed seed must be eligible')
    parent={u:u for row in eligible for u in row['units']}
    def root(u):
        while parent[u]!=u:parent[u]=parent[parent[u]];u=parent[u]
        return u
    for row in eligible:
        first=row['units'][0]
        for u in row['units'][1:]:parent[root(u)]=root(first)
    components={}
    for row in eligible:components.setdefault(root(row['units'][0]),[]).append(row)
    comp=sorted((dict(word_indices=[r['index'] for r in wordrows],unit_labels=sorted({u for r in wordrows for u in r['units']})) for wordrows in components.values()),key=lambda c:(-len(c['word_indices']),c['word_indices'][0]))
    seed_component=next(c for c in comp if seeds[0]['index'] in c['word_indices'])
    selected=[seeds[0]]
    while len(selected)<target_words:
        used={u for row in selected for u in row['units']}
        nextrow=next((row for row in eligible if row not in selected and set(row['units'])&used),None)
        if nextrow is None:break
        selected.append(nextrow)
    active=sorted({u for row in selected for u in row['units']})
    reason='INSUFFICIENT_CONNECTED_WORDS' if len(selected)<target_words else ('ACTIVE_INVENTORY_CAP' if len(active)>active_cap else None)
    return dict(max_units=max_units,eligible_rows=eligible,components=comp,seed_component=seed_component,selected_rows=selected,active_units=active,selection_status='READY' if reason is None else 'REFUSED',refusal_reason=reason)
