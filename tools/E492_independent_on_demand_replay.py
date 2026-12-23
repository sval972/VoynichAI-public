"""CPS-style explicit stack; no calls to recursive dictionary search."""
def replay(encoded,vocabulary,max_expansion,max_nodes,max_word_checks,max_solutions):
    words=sorted(set(vocabulary));wordset=set(words);stack=[('search',tuple(range(len(encoded))),{})];nodes=0;checks=0;solutions=[];seen=set();censored=False
    while stack:
        task=stack.pop();kind=task[0]
        if kind in ['search','parse']:
            if nodes>=max_nodes:censored=True;break
            nodes+=1
        if kind=='search':
            _,remaining,key=task
            if not remaining:
                signature=tuple(sorted(key.items()))
                if signature not in seen:
                    seen.add(signature);solutions.append([list(v) for v in signature])
                    if len(solutions)>=max_solutions:censored=True;break
                continue
            ranks=[]
            for index in remaining:
                row=encoded[index];ranks.append(((len(set(row)-set(key)),-sum(u in key for u in row),-(len(row)-len(set(row))),index),index))
            index=min(ranks)[1];row=encoded[index];rest=tuple(i for i in remaining if i!=index)
            if set(row)<=set(key):
                if checks>=max_word_checks:censored=True;break
                checks+=1
                if ''.join(key[u] for u in row) in wordset:stack.append(('search',rest,key))
            else:
                lo=sum(len(key[u]) if u in key else 1 for u in row);hi=sum(len(key[u]) if u in key else max_expansion for u in row)
                eligible=[word for word in words if lo<=len(word)<=hi];stack.append(('word_loop',row,rest,key,eligible,0))
        elif kind=='word_loop':
            _,row,rest,key,eligible,index=task
            if index==len(eligible):continue
            if checks>=max_word_checks:censored=True;break
            checks+=1;stack.append(('word_loop',row,rest,key,eligible,index+1));stack.append(('parse',row,eligible[index],0,0,rest,key))
        else:
            _,row,text,pos,offset,rest,key=task
            if pos==len(row):
                if offset==len(text):stack.append(('search',rest,key))
                continue
            u=row[pos]
            if u in key:
                value=key[u]
                if text.startswith(value,offset):stack.append(('parse',row,text,pos+1,offset+len(value),rest,key))
                continue
            lo=sum(len(key[v]) if v in key else 1 for v in row[pos+1:]);ceiling=min(max_expansion,len(text)-offset-lo);used=set(key.values())
            for n in range(ceiling,0,-1):
                value=text[offset:offset+n]
                if value in used:continue
                new=dict(key);new[u]=value;stack.append(('parse',row,text,pos+1,offset+n,rest,new))
    return dict(status='CENSORED' if censored else 'COMPLETE',solutions=solutions,solutions_found=len(solutions),model_unique_key=not censored and len(solutions)==1,nodes=nodes,word_checks=checks,vocabulary_distinct=len(words),historical_truth_not_certified=True,local_relation_truncation_absent=True)
