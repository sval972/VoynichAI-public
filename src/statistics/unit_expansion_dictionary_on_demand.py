"""Generate dictionary matches under the currently shared injective key."""
def infer_on_demand(encoded,vocabulary,max_expansion=16,max_nodes=500000,
                    max_word_checks=500000,max_solutions=128):
    if any(type(v) is not int or v<1 for v in [max_expansion,max_nodes,max_word_checks,max_solutions]):raise ValueError('Positive integer bounds required')
    if not encoded or any(not row or any(type(u) is not int or u<0 for u in row) for row in encoded):raise ValueError('Opaque integer unit words required')
    if any(type(w) is not str or not w for w in vocabulary):raise ValueError('Literal nonempty vocabulary required')
    words=sorted(set(vocabulary));wordset=set(words);key={};used=set();solutions=[];seen=set();nodes=0;checks=0;censored=False
    def enter():
        nonlocal nodes,censored
        if censored:return False
        if nodes>=max_nodes:censored=True;return False
        nodes+=1;return True
    def check_word():
        nonlocal checks,censored
        if checks>=max_word_checks:censored=True;return False
        checks+=1;return True
    def search(remaining):
        nonlocal censored
        if not enter():return
        if not remaining:
            signature=tuple(sorted(key.items()))
            if signature not in seen:
                seen.add(signature);solutions.append([list(v) for v in signature])
                if len(solutions)>=max_solutions:censored=True
            return
        # A deterministic heuristic; no plaintext/actual key is consulted.
        def rank(i):
            row=encoded[i];unbound=set(row)-set(key)
            return len(unbound),-sum(u in key for u in row),-(len(row)-len(set(row))),i
        index=min(remaining,key=rank);units=encoded[index];rest=tuple(i for i in remaining if i!=index)
        if all(u in key for u in units):
            if check_word() and ''.join(key[u] for u in units) in wordset:search(rest)
            return
        minimum=sum(len(key[u]) if u in key else 1 for u in units)
        maximum=sum(len(key[u]) if u in key else max_expansion for u in units)
        for word in words:
            if not minimum<=len(word)<=maximum:continue
            if not check_word():return
            parse(units,word,0,0,rest)
            if censored:return
    def parse(units,text,pos,offset,rest):
        if not enter():return
        if pos==len(units):
            if offset==len(text):search(rest)
            return
        u=units[pos]
        if u in key:
            v=key[u]
            if text.startswith(v,offset):parse(units,text,pos+1,offset+len(v),rest)
            return
        min_rest=sum(len(key[v]) if v in key else 1 for v in units[pos+1:])
        ceiling=min(max_expansion,len(text)-offset-min_rest)
        for n in range(1,ceiling+1):
            value=text[offset:offset+n]
            if value in used:continue
            key[u]=value;used.add(value);parse(units,text,pos+1,offset+n,rest);used.remove(value);del key[u]
            if censored:return
    search(tuple(range(len(encoded))))
    return dict(status='CENSORED' if censored else 'COMPLETE',solutions=solutions,solutions_found=len(solutions),model_unique_key=not censored and len(solutions)==1,nodes=nodes,word_checks=checks,vocabulary_distinct=len(words),historical_truth_not_certified=True,local_relation_truncation_absent=True)
