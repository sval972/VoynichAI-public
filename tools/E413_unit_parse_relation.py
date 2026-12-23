"""All inverses of an explicit spelling codebook; no intrinsic-unit claim."""
def relation(word,rules,path_cap=10000,node_cap=10000):
    if not isinstance(word,str) or not word:raise ValueError('Nonempty literal input required')
    if any(type(v) is not int or v<1 for v in [path_cap,node_cap]):raise ValueError('Positive integer caps required')
    if not isinstance(rules,list) or not rules or any(not isinstance(r,dict) or not isinstance(r.get('code'),str) or not r['code'] or not isinstance(r.get('spelling'),str) or not r['spelling'] or type(r.get('source_line')) is not int for r in rules):raise ValueError('Explicit literal rules required')
    if len({r['code'] for r in rules})!=len(rules) or len({r['spelling'] for r in rules})!=len(rules):raise ValueError('Unique source codes/spellings required')
    ordered=sorted(rules,key=lambda r:(r['source_line'],r['code'],r['spelling']));limit=min(len(word)+1,node_cap);edges=[];out={i:[] for i in range(limit)}
    for start in range(limit):
        for rule in ordered:
            end=start+len(rule['spelling'])
            if end<=len(word) and word[start:end]==rule['spelling']:
                edge=dict(start=start,end=end,code=rule['code'],spelling=rule['spelling'],source_line=rule['source_line']);edges.append(edge);out[start].append(edge)
    graph_complete=limit==len(word)+1;counts={len(word):1}
    if graph_complete:
        for i in range(len(word)-1,-1,-1):counts[i]=sum(counts[e['end']] for e in out[i])
    paths=[]
    def walk(offset,path):
        if len(paths)>=path_cap:return
        if offset==len(word):paths.append(path);return
        for edge in out.get(offset,[]):walk(edge['end'],path+[dict(edge)])
    walk(0,[]);total=counts.get(0) if graph_complete else None;complete=graph_complete and total<=path_cap
    return dict(status='COMPLETE' if complete else 'CENSORED',word=word,nodes=list(range(limit)),edges=edges,paths=paths,paths_retained=len(paths),exact_total_paths=total,graph_complete=graph_complete,paths_complete=complete,no_parse_certified=complete and total==0,unique_route_certified=complete and total==1,code_sequences=[[e['code'] for e in p] for p in paths],intrinsic_unit_truth='UNKNOWN')
