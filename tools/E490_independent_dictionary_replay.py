"""Explicit-stack replay, independent of the recursive crib/join solvers."""
def crib(units,text,length,nodecap,solutioncap):
    stack=[(0,0,0,{})];nodes=0;solutions=[];censored=False
    while stack:
        if nodes>=nodecap:censored=True;break
        word,pos,off,key=stack.pop();nodes+=1
        if word==1:
            solutions.append([[u,key[u]] for u in sorted(key)])
            if len(solutions)>=solutioncap:censored=True;break
            continue
        if pos==len(units):
            if off==len(text):stack.append((1,0,0,key))
            continue
        u=units[pos]
        if u in key:
            v=key[u]
            if text.startswith(v,off):stack.append((0,pos+1,off+len(v),key))
            continue
        ceiling=min(length,len(text)-off-(len(units)-pos-1));used=set(key.values())
        for n in range(ceiling,0,-1):
            value=text[off:off+n]
            if value in used:continue
            new=dict(key);new[u]=value;stack.append((0,pos+1,off+n,new))
    return dict(status='CENSORED' if censored else 'COMPLETE',nodes=nodes,solutions=solutions)

def replay(encoded,vocabulary,bounds):
    words=sorted(set(vocabulary));relations=[];statuses=[];cribnodes=0;calls=0;globalstop=False
    for units in encoded:
        rows=[];seen=set();complete=True
        for word in [w for w in words if len(units)<=len(w)<=len(units)*bounds['max_expansion']]:
            if globalstop or cribnodes>=bounds['total_crib_nodes']:complete=False;globalstop=True;break
            available=min(bounds['per_crib_nodes'],bounds['total_crib_nodes']-cribnodes)
            r=crib(units,word,bounds['max_expansion'],available,bounds['per_crib_solutions']);cribnodes+=r['nodes'];calls+=1
            if r['status']!='COMPLETE':complete=False
            for key in r['solutions']:
                signature=tuple(map(tuple,key))
                if signature in seen:continue
                seen.add(signature);rows.append(dict(word=word,key=key))
                if len(rows)>=bounds['local_row_cap']:complete=False;break
            if len(rows)>=bounds['local_row_cap']:break
        relations.append(rows);statuses.append('COMPLETE' if complete else 'CENSORED')
    order=sorted(range(len(encoded)),key=lambda i:(len(relations[i]),i));nodes=0;checks=0;keys=[];seen=set();censored=False
    stack=[dict(depth=0,key={},entered=False,index=0)]
    while stack:
        f=stack[-1]
        if not f['entered']:
            if nodes>=bounds['join_nodes']:censored=True;break
            nodes+=1;f['entered']=True
            if f['depth']==len(order):
                signature=tuple(sorted(f['key'].items()))
                if signature not in seen:
                    seen.add(signature);keys.append([list(v) for v in signature])
                    if len(keys)>=bounds['join_solutions']:censored=True;break
                stack.pop();continue
        relation=relations[order[f['depth']]]
        if f['index']==len(relation):stack.pop();continue
        if checks>=bounds['join_checks']:censored=True;break
        row=relation[f['index']];f['index']+=1;checks+=1;new=dict(f['key']);valid=True
        for u,v in row['key']:
            if u in new:
                if new[u]!=v:valid=False;break
            elif v in new.values():valid=False;break
            else:new[u]=v
        if valid:stack.append(dict(depth=f['depth']+1,key=new,entered=False,index=0))
    complete=all(v=='COMPLETE' for v in statuses) and not censored
    return dict(status='COMPLETE' if complete else 'CENSORED',solutions=keys,solutions_found=len(keys),model_unique_key=complete and len(keys)==1,crib_nodes=cribnodes,crib_calls=calls,local_status=statuses,relations=relations,join_order=order,join_nodes=nodes,join_checks=checks,join_censored=censored,all_local_complete=all(v=='COMPLETE' for v in statuses),vocabulary_distinct=len(words),historical_truth_not_certified=True)
