"""Independent backward suffix maximum; complete suffix witnesses end in n."""
from fractions import Fraction
from tools.E695_independent_literal_oracle import IndependentPrior

def reverse_viterbi(text,model):
    prior=IndependentPrior(model);cache={};n=len(text)
    def probability(ctx,c):
        pair=(ctx,c)
        if pair not in cache:cache[pair]=Fraction(10*prior.counts.get(ctx,{}).get(c,0)+1,10*prior.totals.get(ctx,0)+len(prior.alphabet))
        return cache[pair]
    def contexts(j):
        if j==0:return [('<BOS>','<BOS>')]
        if j==1:return [('<BOS>',text[0])]
        return sorted({(text[j-2],text[j-1]),(' ',text[j-1])})
    following={ctx:dict(best=probability(ctx,'<EOS>'),count=1,witnesses=[(n,)]) for ctx in contexts(n)}
    for j in range(n-1,-1,-1):
        current={}
        for ctx in contexts(j):
            best=None;count=0;witnesses=[]
            for gap in ([False] if j==0 else [False,True]):
                history=ctx;p=Fraction(1)
                for c in (' ' if gap else '')+text[j]:p*=probability(history,c);history=(history[1],c)
                suffix=following[history];value=p*suffix['best'];cuts=[((j,) if gap else ())+w for w in suffix['witnesses']]
                if best is None or value>best:best=value;count=suffix['count'];witnesses=cuts
                elif value==best:count+=suffix['count'];witnesses=sorted(set(witnesses+cuts))[:2]
            current[ctx]=dict(best=best,count=count,witnesses=witnesses)
        following=current
    root=following[('<BOS>','<BOS>')];best=root['best'];return dict(maximum_rendering_probability=dict(numerator=str(best.numerator),denominator=str(best.denominator)),best_rendering_count=root['count'],best_cut_witnesses=[list(w) for w in root['witnesses']],admissible_renderings=1<<(n-1),peak_forward_states=1 if n==1 else 2)
