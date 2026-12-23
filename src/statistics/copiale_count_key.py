"""Fit a line-count key and evaluate individual documented code values."""
from collections import Counter
import hashlib
import zlib
import numpy as np
from src.statistics.answer_count_projection import project_string

VIEW="LETTER_LITERAL_FOLD_V1"


def authenticated_prefix(stream,expected,receipt):
    """Never inflate beyond the last authorized newline; authenticate before yielding."""
    inflater=zlib.decompressobj(16+zlib.MAX_WBITS)
    digest=hashlib.sha256()
    count=0
    compressed=0
    pending=b""
    buffer=bytearray()
    while count<len(expected):
        remaining=len(expected)-count
        # A block of r-1 bytes cannot contain r newline characters. For the
        # final rows emit exactly one byte, so even an empty record cannot leak.
        limit=min(8192,remaining-1) if remaining>8 else 1
        output=inflater.decompress(pending,limit)
        pending=inflater.unconsumed_tail
        if not output:
            if not pending:
                payload=stream.read(32 if remaining>8 else 1)
                if not payload:raise ValueError("unexpected end of authorized gzip prefix")
                digest.update(payload)
                compressed+=len(payload)
                pending=payload
            continue
        for part in output.splitlines(keepends=True):
            buffer.extend(part)
            if buffer.endswith(b"\n"):
                row=bytes(buffer)
                assert hashlib.sha256(row).hexdigest()==expected[count]
                count+=1
                buffer.clear()
                yield row
        assert len(buffer)<2_000_000
    assert not buffer
    receipt.update(rows=count,compressed_bytes=compressed,prefix_sha256=digest.hexdigest())


def train(rows,parity,mode,audit):
    fit=[r for r in rows if r[0]%2==parity]
    codes=sorted({c for _,x,_ in fit for c in x})
    letters=sorted({c for _,_,y in fit for c in y})
    a=np.array([[x[c] for c in codes] for _,x,y in fit],dtype=float)
    y=np.array([[z[c] for c in letters] for _,x,z in fit],dtype=float)
    pages=np.array([p for p,x,z in fit])
    fixed=0
    if mode=="PAGE":
        grouped=[pages==p for p in sorted(set(pages))]
        a=np.array([a[idx].mean(axis=0) for idx in grouped])
        y=np.array([y[idx].mean(axis=0) for idx in grouped])
    elif mode=="SHUFFLE":
        ix=np.arange(len(fit))
        for p in sorted(set(pages)):
            order=sorted(np.flatnonzero(pages==p),key=lambda j:(sum(fit[j][2].values()),j))
            for h in range(0,len(order),4):
                chunk=order[h:h+4]
                ix[chunk]=chunk[1:]+chunk[:1]
                fixed+=int(len(chunk)==1)
        y=y[ix]
    else:
        assert mode=="LINE"
    a=a-a.mean(axis=0)
    y=y-y.mean(axis=0)
    eye=np.eye(len(codes))
    if audit:
        coeff=np.linalg.lstsq(np.vstack((a,eye)),np.vstack((y,np.zeros((len(codes),len(letters))))),rcond=None)[0]
    else:
        coeff=np.linalg.solve(a.T@a+eye,a.T@y)
    assert np.max(np.abs(a.T@(a@coeff-y)+coeff))<1e-6
    mapping={}
    for c,scores in zip(codes,coeff):
        best=float(np.max(scores))
        # Numerical ties in the solver correspond to the same lexical decision.
        mapping[c]=next(l for l,v in zip(letters,scores) if v>=best-1e-11) if best>.5+1e-11 else ""
    return dict(mapping=mapping,fixed=fixed,equations=len(a))


def key_class(values):
    if not values:return "absent",None
    if any(v["kind"]=="CONTEXT_OPERATOR" for v in values):return "context",None
    if any(v["kind"] not in ("SPACE_OUTPUT","LETTER_OR_CHUNK") for v in values):return "opaque",None
    outputs={project_string(v["value"],VIEW) if v["kind"]=="LETTER_OR_CHUNK" else "" for v in values}
    if len(outputs)>1:return "ambiguous",None
    value=outputs.pop()
    if not value:return "space_only",""
    return ("letter" if len(value)==1 else "multiletter"),value


def score(rows,parity,fit,key):
    counts=Counter()
    held=Counter()
    error=denom=exact=lines=0
    for page,x,y in rows:
        if page%2==parity:
            counts.update(x)
            continue
        held.update(x)
        predicted=Counter()
        for code,n in x.items():
            if out:=fit["mapping"].get(code):
                predicted[out]+=n
        error+=sum(abs(y[k]-predicted[k]) for k in y.keys()|predicted.keys())
        denom+=y.total()
        exact+=predicted==y
        lines+=1
    classes=Counter()
    eligible=[]
    for code in sorted(counts.keys()|held.keys()|key.keys()):
        cat,value=key_class(key.get(code))
        classes[cat]+=1
        if cat=="letter" and counts[code]>=10:
            eligible.append((code,held[code],value==fit["mapping"][code]))
    n=len(eligible)
    hits=sum(correct for _,_,correct in eligible)
    h=sum(w for _,w,_ in eligible)
    hc=sum(w*correct for _,w,correct in eligible)
    return dict(types=n,correct_types=hits,held=h,correct_held=hc,
                type_rate=hits/n if n else 0,held_rate=hc/h if h else 0,
                classes=dict(classes),rare_letter=sum(key_class(key.get(c))[0]=="letter" and counts[c]<10 for c in counts.keys()|held.keys()|key.keys()),
                lines=lines,whole_bags_exact=exact,count_error=error,held_letters=denom,error_per_letter=error/denom)
