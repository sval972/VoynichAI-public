"""Independent entropy-chain evaluation from weighted joint assignments."""
from collections import Counter
from math import log2,fsum

def decompose_by_entropy(counts,C,D):
    events=[((i,j,C[i],D[j]),n) for i,row in enumerate(counts) for j,n in enumerate(row) if n];N=sum(n for _,n in events)
    def H(*variables):
        buckets=Counter()
        for values,n in events:buckets[tuple(values[v] for v in sorted(set(variables)))]+=n
        return log2(N)-fsum(n*log2(n) for n in buckets.values())/N
    def I(a,b,*condition):return H(a,*condition)+H(b,*condition)-H(*condition)-H(a,b,*condition)
    total=I(0,1);coarse=I(2,3);m1=I(0,3,2);m2=I(2,1,3);within=I(0,1,2,3)
    return dict(total=total,coarse=coarse,mixed_x_to_D_given_C=m1,mixed_C_to_y_given_D=m2,within_fixed_classes=within,residual=total-coarse,chain_sum=coarse+m1+m2+within)

def direct_word_signatures(words):
    whole={};letters={};starts={};ends={};inside={};edges={}
    def inc(d,k):d[k]=d.get(k,0)+1
    for index,word in enumerate(words):
        inc(whole,word);inc(starts,word[0]);inc(ends,word[-1])
        for j,char in enumerate(word):
            inc(letters,char)
            if j:inc(inside,(word[j-1],char))
        if index:inc(edges,(words[index-1][-1],word[0]))
    N=len(words)-1;left={};right={}
    for (a,b),n in edges.items():left[a]=left.get(a,0)+n;right[b]=right.get(b,0)+n
    H=lambda values: -sum((n/N)*log2(n/N) for n in values) if N else 0.0
    mi=H(left.values())+H(right.values())-H(edges.values())
    return dict(word_multiset=dict(sorted(whole.items())),symbol_counts=dict(sorted(letters.items())),initial_counts=dict(sorted(starts.items())),final_counts=dict(sorted(ends.items())),within_bigrams=[[a,b,n] for (a,b),n in sorted(inside.items())],boundary_pairs=[[a,b,n] for (a,b),n in sorted(edges.items())],boundary_mi=mi)
