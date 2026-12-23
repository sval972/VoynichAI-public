"""Measure identifiability of source sign sequences and visible boundaries under a learned code."""
from collections import Counter, defaultdict
from functools import lru_cache
from src.statistics import unanchored_reading_code as reading


def decode_options(target, code, size, backwards=False):
    if backwards:
        target = tuple(s[::-1] for s in target)
        code = {c:tuple(s[::-1] for s in row) for c,row in code.items()}
    emissions = list(code.values())
    zero = tuple("" for _ in target)
    visible = [row for row in emissions if row!=zero]
    def count(rows, remaining):
        @lru_cache(maxsize=None)
        def visit(pos, left):
            end = all(p==len(s) for p,s in zip(pos,target))
            if left==0:
                return int(end)
            n = int(end and left<0)
            for row in rows:
                if all(s.startswith(piece,p) for s,p,piece in zip(target,pos,row)):
                    nxt = tuple(i+len(piece) for i,piece in zip(pos,row))
                    n += visit(nxt, left-1 if left>0 else -1)
                    if n>=2:
                        return 2
            return n
        return visit(tuple(0 for _ in target),remaining)
    unrestricted = count(visible,-1)
    if zero in emissions and unrestricted:
        unrestricted=2
    return unrestricted,count(emissions,size),count(sorted(set(visible)),-1)


def fixed_codes(books, folds, fold, audit):
    fg=books["FG_FSG"]
    codes={}
    for v in reading.VIEWS:
        target=books[v]
        fit=defaultdict(Counter)
        for k in sorted(fg.keys()&target.keys()):
            if folds[k[0]]!=fold and len(fg[k])==len(target[k]):
                for w,t in zip(fg[k],target[k]):
                    fit[w][t]+=1
        candidates,_=reading.candidates(fit,audit)
        codes[v]={c:reading.best(counts) for c,counts in candidates.items()}
    return codes


def fold_tables(books,folds,fold,audit):
    codes=fixed_codes(books,folds,fold,audit)
    both=sorted(set.intersection(*(set(c) for c in codes.values())))
    full={v:{c:(s,) for c,s in data.items()} for v,data in codes.items()}
    joint={c:tuple(codes[v][c] for v in reading.VIEWS) for c in both}
    common={v:{c:full[v][c] for c in both} for v in reading.VIEWS}
    inventories={**full,"JOINT":joint,**{v+"_COMMON":c for v,c in common.items()}}
    @lru_cache(maxsize=None)
    def parse(view,target,n):
        options=decode_options(target,inventories[view],n)
        if audit:
            assert options==decode_options(target,inventories[view],n,True)
        return options

    seen={v:{w for k,ws in book.items() if folds[k[0]]!=fold for w in ws} for v,book in books.items()}
    result=defaultdict(lambda:defaultdict(Counter))
    examples={}
    def increment(tag,k,word,target,code,unseen,rank):
        available=all(c in code for c in word)
        exact=available and tuple("".join(code[c][j] for c in word) for j in range(len(target)))==target
        a,b,c=parse(tag,target,len(word))
        if exact:
            assert min(a,b,c)>0
        for layer in (["ALL","UNSEEN"] if unseen else ["ALL"]):
            row=result[tag+"/"+layer][k[0]]
            row["words"]+=1
            row["covered_forward"]+=int(available)
            row["exact"]+=int(exact)
            row["no_preimage"]+=int(a==0)
            row["unique_wrong"]+=int(a==1 and not exact)
            for name,number in zip(("identity","length_identity","visible"),(a,b,c)):
                row[name+"_unique_exact"]+=int(exact and number==1)
                row[name+"_ambiguous_exact"]+=int(exact and number==2)
        key=(tag,exact,a,b,c)
        if key not in examples:
            examples[key]=dict(view=tag,line=k,rank=rank,source=word,target=target,exact=exact,counts=(a,b,c))
        return exact,(a,b,c)

    fg=books["FG_FSG"]
    for k,source in sorted(fg.items()):
        if folds[k[0]]!=fold:continue
        targets={v:books[v][k] for v in reading.VIEWS if k in books[v] and len(books[v][k])==len(source)}
        for rank,w in enumerate(source):
            for v,ws in targets.items():
                t=(ws[rank],)
                increment(v,k,w,t,full[v],w not in seen["FG_FSG"] and t[0] not in seen[v],rank)
            if len(targets)!=2:continue
            t=tuple(targets[v][rank] for v in reading.VIEWS)
            new=w not in seen["FG_FSG"] and all(s not in seen[v] for v,s in zip(reading.VIEWS,t))
            exact,j=increment("JOINT",k,w,t,joint,new,rank)
            separate=[increment(v+"_COMMON",k,w,(s,),common[v],new,rank)[1] for v,s in zip(reading.VIEWS,t)]
            if exact:
                for layer in (["ALL","UNSEEN"] if new else ["ALL"]):
                    row=result["JOINT/"+layer][k[0]]
                    for index,name in enumerate(("identity","length_identity","visible")):
                        row[name+"_resolved_over_both"]+=int(j[index]==1 and all(s[index]==2 for s in separate))
                        # Joint visible ambiguity may project to a single tiling on either individual tape.
                        if index!=2: assert j[index]<=min(s[index] for s in separate)
    return dict(counts=result,examples=list(examples.values()),inventories=inventories)
