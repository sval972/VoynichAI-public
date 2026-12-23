"""Stricter family and exact graph calculation on external or invented writing only."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
import json, random
from tools.homophone_exchangeability import features, one_pair, render
from tools.relative_key_challenge import books, seed


def adjusted(pvalues):
    assert len(pvalues)<=78
    accepted=[]
    for r,e in enumerate(sorted(pvalues,key=lambda k:(pvalues[k],k))):
        if pvalues[e]*(78-r)>Fraction(1,80):break
        accepted.append(e)
    return sorted(accepted)


def maximum(n,edges):
    neighbors=[0]*n
    for a,b in edges:neighbors[a]|=1<<b;neighbors[b]|=1<<a
    valid=bytearray(1<<n);valid[0]=1;best=0
    for subset in range(1,1<<n):
        v=(subset&-subset).bit_length()-1
        rest=subset^(1<<v)
        if valid[rest] and rest&~neighbors[v]==0:
            valid[subset]=1
            if subset.bit_count()>best.bit_count():best=subset
    result=[v for v in range(n) if best&(1<<v)]
    # Independent combination enumeration from large to small.
    links=set(map(tuple,edges))
    for k in reversed(range(n+1)):
        witness=next((s for s in combinations(range(n),k) if all(e in links for e in combinations(s,2))),None)
        if witness is not None:
            assert k==len(result)
            break
    return result


def readout(train,test,truth):
    order=sorted([(len(rows),h) for h,rows in train.items() if rows],reverse=True)
    cutoff=order[13][0] if len(order)>13 else 0
    slate=sorted(h for n,h in order[:13] if n>cutoff)
    values=[{},{}]
    for a,b in combinations(range(len(slate)),2):
        vals,*_=one_pair(train,test,slate[a],slate[b])
        for v,p in zip(values,vals):v[a,b]=p
    output=[]
    for v in values:
        edges=adjusted(v);c=maximum(len(slate),edges)
        output.append(dict(edges=edges,clique=c,
            false_edges=sum(truth[slate[a]]==truth[slate[b]] for a,b in edges),
            pvalues=[[a,b,str(p)] for (a,b),p in sorted(v.items())]))
    return dict(handles=len(slate),family=78,available=len(values[0]),
                distinct_values=len({truth[h] for h in slate}),methods=output)


def low_value_writer(words,sz,rank,ns,rng,six):
    sizes=[3,2,2,2,2,2] if six else [3,3,3,2,2]
    groups=[[seed(ns+str(k)+'/'+str(v)) for v in range(n)] for k,n in enumerate(sizes)]
    truth={h:k for k,g in enumerate(groups) for h in g}
    blocks=defaultdict(list);start=0;offset=0
    for i,n in enumerate(sz):
        # Each sheet has a fixed distribution for each underlying value.
        weights=[[1+(j+i+k)%len(g) for j in range(len(g))] for k,g in enumerate(groups)]
        for w in words[start:start+n]:
            form=[]
            for x in w:
                k=rank.get(x,seed(x))%len(groups)
                form+=rng.choices(groups[k],weights=weights[k],k=1)
            for j,h in enumerate(form):
                blocks[h].append((offset,i,(j==0)+2*(j+1==len(form)),
                                  form[j-1] if j else -1,form[j+1] if j+1<len(form) else -2,h))
                offset+=1
        start+=n
    assert start==len(words)
    return blocks,truth


def study():
    q=json.loads(Path('results/preparation/exchangeability_opportunity.json').read_bytes())['IT/A']
    sz=[q[t+'_block_sizes'] for t in ('fit','held')]
    results=[]
    for language in ('Arabic','Latin'):
        words=[]
        for title,blocks in zip(('GEN','EXO'),sz):
            n=sum(blocks);words.append([w for w in books(language,title,3*n) if len(w)>=2][:n])
        count=Counter(''.join(words[0]));common=sorted(count,key=lambda c:(-count[c],c))
        stems=[common[i] for i in (0,2,9)]
        for kind in ('independent','bijection','context','cycle','five','six'):
            for rep in range(12 if kind in ('independent','five','six') else 1):
                ns=f'homophone/{language}/IT/A/{rep}/'
                rng=random.Random(seed(ns+kind))
                if kind in ('five','six'):
                    a,b=[low_value_writer(w,s,{c:i for i,c in enumerate(common)},ns,rng,kind=='six') for w,s in zip(words,sz)]
                    train,truth=a;test,other=b;assert truth==other and len(truth)==13
                else:
                    train,test=[render(w,s,stems,kind,rng,ns) for w,s in zip(words,sz)]
                    truth={seed(ns+c):c for text in words for w in text for c in w}
                    truth.update({seed(ns+'/alias/'+c):c for c in stems})
                results.append(dict(language=language,kind=kind,rep=rep,**readout(train,test,truth)))
    return results


def fixtures():
    assert maximum(4,[(0,1),(1,2),(1,3),(2,3)])==[1,2,3]
    assert not adjusted({(0,1):Fraction(1,6200)})
    assert adjusted({(0,1):Fraction(1,6240)})==[(0,1)]
    # The identities are tied in fitting, and their contexts are identical.
    # Enumerate every placement of two A's in four held positions.
    from tools.homophone_exchangeability import fixtures as tails
    from tools.exchangeability_opportunity import eligible
    groups=tails()
    for sub in combinations(range(4),2):
        def records(indices):
            d=defaultdict(list)
            for i in range(4):
                h=1 if i in indices else 2;d[h].append((i,0,1,-1,9,h))
            return d
        # Only parity could distinguish. Balance each fitting class across
        # both parities so the full reader has a constant low prediction.
        vals,*_=one_pair(records({0,1}),records(sub),1,2)
        assert vals==[1,1]
    for a,b in combinations('abcdefghijklmnopqrstuvwxyz',2):
        words=['edge',a+b,b+a,'[?:x]','end']
        rep=str.maketrans(a+b,b+a)
        masked=lambda w:json.dumps(w).replace('e','~').replace('o','~')
        boundaries=json.dumps(['certain','certain','uncertain','certain'])
        assert eligible(masked(words),boundaries)==eligible(masked([w.translate(rep) for w in words]),boundaries)
    # Strong Holm validity under arbitrary cross-pair dependence by the
    # union bound and superuniform p-values. A stricter family cannot
    # increase the errors in the exact 70-assignment control.
    from tools.homophone_exchangeability import tail
    strict_errors=0
    for selected in combinations(range(8),4):
        ps={i:tail([(8,4,4,len(set(selected)&set(region)))])[0] for i,region in enumerate(
            [(0,1,2,3),(1,2,3,4),(4,5,6,7)])}
        strict_errors+=bool(adjusted(ps))
    assert strict_errors==0
    return dict(**groups,strict_false_family=strict_errors,constant_tied_cases=6,label_swaps=325)


if __name__=='__main__':
    controls=fixtures();rows=study()
    dest=Path('results/preparation/it_a_strict_merge_calibration.json')
    dest.write_text(json.dumps(dict(controls=controls,rows=rows),separators=(',',':'))+'\n')
    for lang,kind in product(('Arabic','Latin'),('independent','five','six','bijection','context','cycle')):
        sub=[r for r in rows if (r['language'],r['kind'])==(lang,kind)]
        sizes=[len(r['methods'][0]['clique']) for r in sub]
        print(lang,kind,'cliques',sizes,'false-edges',sum(r['methods'][0]['false_edges'] for r in sub),
              'tested-handles',sorted({r['handles'] for r in sub}))
