"""Fine-endpoint/length conditioned literal-repeat placement, exact arithmetic."""
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import combinations,permutations,product
from random import Random


def statistic(states):return sum(a==b for a,b in zip(states,states[1:]))


def pools(row,features):
    out=defaultdict(list)
    for i in range(1,len(row['states'])-1):out[tuple(features[row['states'][i]])].append(i)
    return dict(sorted(out.items()))


def expected(row,features,audit):
    states=row['states'];n=len(states);cells=pools(row,features)
    def key(i):return ('fixed',i) if i in (0,n-1) else ('body',tuple(features[states[i]]))
    if audit:
        result=Fraction()
        for i in range(n-1):
            a,b=key(i),key(i+1);pa=[i] if a[0]=='fixed' else cells[a[1]];pb=[i+1] if b[0]=='fixed' else cells[b[1]]
            choices=[states[x]==states[y] for x in pa for y in pb if a!=b or x!=y];result+=Fraction(sum(choices),len(choices))
        return result
    counts={k:Counter(states[i] for i in ps) for k,ps in cells.items()};result=Fraction()
    for i in range(n-1):
        a,b=key(i),key(i+1)
        if a[0]==b[0]=='fixed':result+=int(states[i]==states[i+1])
        elif a[0]=='fixed':result+=Fraction(counts[b[1]][states[i]],sum(counts[b[1]].values()))
        elif b[0]=='fixed':result+=Fraction(counts[a[1]][states[i+1]],sum(counts[a[1]].values()))
        elif a==b:
            c=counts[a[1]];N=sum(c.values());result+=Fraction(sum(x*(x-1) for x in c.values()),N*(N-1))
        # Different fine-feature cells cannot contain an identical literal word.
    return result


def mobility(row,features):
    original=row['states'];before=statistic(original)
    for cell,ps in pools(row,features).items():
        for i,j in combinations(ps,2):
            if original[i]==original[j]:continue
            swapped=list(original);swapped[i],swapped[j]=swapped[j],swapped[i];affected={k for k in (i-1,i,j-1,j) if 0<=k<len(original)-1}
            delta=sum((swapped[k]==swapped[k+1])-(original[k]==original[k+1]) for k in affected)
            if delta:
                assert statistic(swapped)-before==delta
                return dict(positions=[i,j],delta=delta,before=before,after=before+delta)
    return None


def draw(rows,features,seed,audit):
    rng=Random(seed);out=[]
    for row in rows:
        original=row['states'];states=list(original)
        for ps in pools(row,features).values():
            values=[original[i] for i in ps]
            if audit:
                for end in range(len(values)-1,0,-1):j=rng.randrange(end+1);values[end],values[j]=values[j],values[end]
            else:rng.shuffle(values)
            for i,w in zip(ps,values,strict=True):states[i]=w
        assert Counter(states)==Counter(original) and states[0]==original[0] and states[-1]==original[-1]
        assert [features[w] for w in states]==[features[w] for w in original];out.append(states)
    return out


def groups(rows,states):
    out=defaultdict(lambda:[0,0,0])
    for row,ws in zip(rows,states,strict=True):
        g=out[row['group']];g[0]+=statistic(ws);g[1]+=len(ws)-1;g[2]+=1
    return dict(out)


def rate(groups):return sum((Fraction(1000*x[0],x[1]) for x in groups.values()),Fraction())/len(groups)


def selfcheck():
    vocabulary=['aaa','aba','aca','bb','qa','ay','qay','qby'];features=[(len(w),w[0],w[-1]) for w in vocabulary]
    sequences=[[3,0,0,1,3],[0,0,1,0],[0,0,1,2,0],[4,6,6,7,5],[0,0],[0,1,0]]
    for sequence in sequences:
        row=dict(states=sequence,group='owned');cells=pools(row,features);plans=[sorted(set(permutations(sequence[i] for i in ps))) for ps in cells.values()];statistics=[]
        for choices in product(*plans):
            states=list(sequence)
            for ps,values in zip(cells.values(),choices,strict=True):
                for i,w in zip(ps,values,strict=True):states[i]=w
            statistics.append(statistic(states));assert [features[w] for w in states]==[features[w] for w in sequence]
        exact=Fraction(sum(statistics),len(statistics));assert exact==expected(row,features,False)==expected(row,features,True)
        for seed in (0,1,73):assert draw([row],features,seed,False)==draw([row],features,seed,True)
        witness=mobility(row,features)
        if witness:assert witness['before'] in statistics and witness['after'] in statistics and witness['delta']!=0
    assert mobility(dict(states=sequences[0]),features) and expected(dict(states=sequences[0]),features,False)==Fraction(2,3)
    assert statistic([3,0,1,0,3])<expected(dict(states=[3,0,1,0,3]),features,False)
    assert statistic([0,0])==expected(dict(states=[0,0]),features,False)
    assert rate({'x':[1,2,1],'y':[0,7,2]})==250
    return dict(exhaustive_tiny_permutations=True,independent_exact_expectation=True,duplicate_occurrences=True,
                fixed_edges_and_short_tails=True,shuffle_replay=True,fine_layout_bag_invariance=True,mobility_witness=True,actual_junction_equal_group_denominator=True)
