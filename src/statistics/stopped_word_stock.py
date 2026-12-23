"""Exact fixed-stock probabilities under a frozen EOS word snapshot."""
from math import exp,expm1,fsum,log
import numpy as np


def compile_stock(stock,alphabet):
    assert alphabet[-1]==" "
    index={char:i for i,char in enumerate(alphabet)}
    states=len(alphabet)+1
    classes=len(alphabet)
    by_width={}
    for width in sorted({len(word) for word in stock}):
        words=sorted(word for word in stock if len(word)==width)
        codes=[[index[char] for char in word] for word in words]
        assert all(word and max(code)<classes-1 for word,code in zip(words,codes,strict=True))
        heads=np.array([code[0] for code in codes],dtype=np.intp)
        seconds=np.array([code[1] for code in codes],dtype=np.intp) if width>1 else None
        tails=[]
        if width>1:
            for code in codes:
                sequence=code+[classes-1]
                tails.append([(a*states+b)*classes+c for a,b,c in zip(sequence,sequence[1:],sequence[2:])])
        by_width[width]=dict(words=words,codes=codes,heads=heads,seconds=seconds,
                            tails=np.array(tails,dtype=np.intp) if width>1 else None)
    return by_width


def forward_normalizer(rows,width):
    state=np.zeros(rows.p.shape[:2])
    state[rows.a,rows.b]=1.
    scale=0.
    for _ in range(width):
        following=np.zeros_like(state)
        following[:,:rows.glyphs]=np.einsum("ab,abc->bc",state,rows.p[:,:,:rows.glyphs])
        total=float(following.sum())
        assert total>0
        state=following/total
        scale+=log(total)
    return scale+log(fsum((state*rows.p[:,:,rows.space]).ravel()))


def backward_normalizer(rows,width):
    harmonics,scales=rows.harmonics(width)
    return log(fsum(rows.p[rows.a,rows.b,:rows.glyphs]*harmonics[width-1][rows.b,:rows.glyphs]))+scales[width-1]


def unfamiliar_probability(rows,compiled,width,audit=False):
    assert 1<=width<=512
    normalizer=forward_normalizer(rows,width) if audit else backward_normalizer(rows,width)
    group=compiled.get(width)
    if group is None:
        return 1.,normalizer,0.
    if audit:
        logs=[]
        for code in group["codes"]:
            a,b=rows.a,rows.b
            terms=[]
            for c in code:
                terms.append(log(float(rows.p[a,b,c])))
                a,b=b,c
            logs.append(fsum(terms)+log(float(rows.p[a,b,rows.space])))
    else:
        first=np.log(rows.p[rows.a,rows.b,group["heads"]])
        if width==1:
            logs=first+np.log(rows.p[rows.b,group["heads"],rows.space])
        else:
            logs=first+np.log(rows.p[rows.b,group["heads"],group["seconds"]])
            logs+=np.log(rows.p.ravel()[group["tails"]]).sum(axis=1)
    peak=max(logs)
    log_mass=peak+log(fsum(exp(value-peak) for value in logs))-normalizer
    assert log_mass<=1e-9,"KNOWN_STOCK_MASS_EXCEEDS_ONE"
    raw=-expm1(log_mass)
    if len(group["words"])==rows.glyphs**width:
        assert abs(raw)<1e-9
        return 0.,normalizer,abs(raw)
    assert -1e-9<=raw<=1+1e-9
    projected=min(1.,max(0.,raw))
    return projected,normalizer,abs(projected-raw)


def word_log_probability(rows,word,normalizer):
    a,b=rows.a,rows.b
    terms=[]
    for char in word:
        c=rows.law.index[char]
        terms.append(log(float(rows.p[a,b,c])))
        a,b=b,c
    return fsum(terms)+log(float(rows.p[a,b,rows.space]))-normalizer
