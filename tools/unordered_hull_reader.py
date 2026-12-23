"""Anonymous distinct inventories. No training alignment, frequencies or plaintext."""
from collections import Counter,defaultdict
from free_hull_invented import certificate,parse
from free_hull_verify import verify,require


def inventory(words):
    xs=tuple(frozenset(words))
    proof=certificate(xs)
    verify(xs,proof)
    return frozenset(proof['paths'])


def equality(row):
    labels={}
    return tuple(labels.setdefault(x,len(labels)) for x in row)


def shared(pair):
    # Encode exact shared signatures. No raw labels enter the signatures.
    palette={s:i for i,s in enumerate(sorted(set(pair[0].values())|set(pair[1].values())))}
    return tuple({v:palette[s] for v,s in side.items()} for side in pair)


def same_size(pair):
    return Counter(pair[0].values())==Counter(pair[1].values())


def uniques(pair):
    def single(colors):
        counts=Counter(colors.values())
        return {c:x for x,c in colors.items() if counts[c]==1}
    a,b=map(single,pair)
    return {a[c]:b[c] for c in a.keys() & b.keys()}


def refine(graphs):
    units=tuple({x:0 for w in g for x in w} for g in graphs)
    words=tuple({w:0 for w in g} for g in graphs)
    baseline=None
    count=0
    while True:
        words=shared([{w:(col,equality(w),tuple(tags[x] for x in w))
                       for w,col in prev.items()} for tags,prev in zip(units,words)])
        if not same_size(words):
            return None
        if baseline is None:
            # First pass sees only equality pattern and unit count in each word.
            links=uniques(words)
            table={}
            for a,b in links.items():
                for x,y in zip(a,b,strict=True):
                    if table.setdefault(x,y)!=y:
                        return None
            if len(set(table.values()))!=len(table):
                return None
            baseline=table,len(links)
        update=[]
        for tags,cs in zip(units,words):
            around=defaultdict(list)
            for w,col in cs.items():
                for i,x in enumerate(w):
                    around[x].append((col,i))
            update.append({x:(tags[x],tuple(sorted(v))) for x,v in around.items()})
        units=shared(update)
        if not same_size(units):
            return None
        size=len(set(units[0].values()))+len(set(words[0].values()))
        if count==size:
            require(baseline[0].items()<=uniques(units).items())
            return words,units,baseline
        require(size>count)
        count=size


def existence(graphs,words,units,limit):
    # Complete color-constrained backtracking until the first verified witness,
    # exhaustion or cap. No branch assignment returned to the reader.
    left,right=graphs
    possibilities=defaultdict(list)
    for w,c in words[1].items():
        possibilities[c].append(w)
    sequence=sorted(left,key=lambda w:len(possibilities[words[0][w]]))
    steps=0
    def search(i,table,inv):
        nonlocal steps
        while i<len(sequence):
            w=sequence[i]
            if any(x not in table for x in w):
                break
            if tuple(table[x] for x in w) not in right:
                return False
            i+=1
        if i==len(sequence):
            require(len(table)==len(inv)==len(units[0])==len(units[1]))
            require({tuple(table[x] for x in w) for w in left}==right)
            return True
        for v in possibilities[words[0][w]]:
            if steps>=limit:
                return None
            steps+=1
            if all(units[0][x]==units[1][y] and table.get(x,y)==y and inv.get(y,x)==x
                   for x,y in zip(w,v,strict=True)):
                state=search(i+1,table|dict(zip(w,v)),inv|dict(zip(v,w)))
                if state is not False:
                    return state
        return False
    forced=uniques(units)
    state=search(0,forced,{v:k for k,v in forced.items()})
    return state,steps


def learn(graphs,limit=100000):
    info=refine(graphs)
    if info is None:
        return dict(state='refinement_reject'),None
    words,units,(baseline,nbase)=info
    status,steps=existence(graphs,words,units,limit)
    if status is not True:
        return dict(state='unresolved' if status is None else 'search_reject',steps=steps),None
    forced=uniques(units)
    return dict(state='verified',steps=steps,units=len(units[0]),single_units=len(forced),
                single_words=len(uniques(words)),base_units=len(baseline),base_words=nbase),(forced,baseline)


def predict(offer):
    x,y,queries=offer
    graphs=inventory(x),inventory(y)
    meta,tables=learn(graphs)
    units={s for w in graphs[0] for s in w}
    def call(w):
        if tables is None:
            return [None,None]
        path=parse(w,units)
        if path is None:
            return [None,None]
        return [''.join(t[x] for x in path) if all(x in t for x in path) else None for t in tables]
    return [meta,[[call(w) for w in block] for block in queries]]
