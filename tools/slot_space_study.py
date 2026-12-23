"""E2401 scoring kernel. Call the native adapter only after the authenticated gate."""
from collections import Counter,defaultdict
from itertools import groupby
from statistics import mean
import math
from tools.slot_space_models import Rivals,slot_reader,convert

def compare(rows):
    """Best exact-cut count for any scalar cutoff within the parser's FP budget."""
    fp=sum(r['gold']==0 and (r['slot'] or 0)>0 for r in rows)
    out={}
    for m in ('SPELL','EDGE','LENGTH'):
        ranked=sorted((r for r in rows if r[m][1] is not None),key=lambda r:-r[m][0])
        wrong=right=0
        threshold=None
        for v,group in groupby(ranked,key=lambda r:r[m][0]):
            block=list(group)
            cost=sum(r['gold']==0 for r in block)
            if wrong+cost>fp:break
            wrong+=cost
            right+=sum(r['gold']==r[m][1] for r in block)
            threshold=v
        out[m]=dict(exact=right,false_insertions=wrong,minimum_score=threshold)
    exact=sum(bool(r['gold']) and r['gold']==r['slot'] for r in rows)
    return out, exact-max(v['exact'] for v in out.values())

def assess(rows):
    curves,gain=compare(rows)
    sheets={r['sheet'] for r in rows}
    deletion={s:compare([r for r in rows if r['sheet']!=s])[1] for s in sorted(sheets)} if len(sheets)>1 else {}
    def decision(r,m):
        t=curves[m]['minimum_score']
        return r[m][1] if t is not None and r[m][0]>=t and r[m][1] is not None else 0
    disag={}
    for m in curves:
        diff=[r for r in rows if r['slot']!=decision(r,m)]
        active=[r for r in diff if r['gold'] and (r['slot'] or decision(r,m))]
        disag[m]=dict(all=len(diff),split_comparisons=len(active),sheets=len({r['sheet'] for r in active}),
            parser_only=sum(r['slot']==r['gold'] for r in active),rival_only=sum(decision(r,m)==r['gold'] for r in active))
    hist=defaultdict(Counter)
    for r in rows:hist[r['input_id']][r['gold']]+=1
    error=sum(sum(g.values())-max(g.values()) for g in hist.values())
    def table(rs):
        c=Counter()
        for r in rs:
            y,p=r['gold'],r['slot']
            c['split' if y else 'intact']+=1
            c['abstain_split' if y else 'abstain_intact']+=int(p is None)
            c['exact_cut']+=int(bool(y) and p==y)
            c['wrong_cut']+=int(bool(y) and p not in (0,None,y))
            c['miss_as_intact']+=int(bool(y) and p==0)
            c['false_insert']+=int(not y and p not in (None,0))
            c['correct_intact']+=int(not y and p==0)
        return c
    n=sum(bool(r['gold']) for r in rows)
    supported=len(sheets)>=10 and n>=200 and all(v['split_comparisons']>=30 and v['sheets']>=8 for v in disag.values())
    passed=supported and gain>=math.ceil(.05*n) and all(d>0 for d in deletion.values())
    return dict(parser=table(rows),known=table([r for r in rows if r['known']]),unseen=table([r for r in rows if not r['known']]),
        rivals=curves,disagreements=disag,irreducible_errors=error,conflicting_inputs=sum(len(g)>1 for g in hist.values()),
        cross_seam=sum(r['cross'] for r in rows),multiple_legal=sum(len(r['alternatives'])>1 for r in rows),
        gain=gain,after_omission=deletion,status='advance' if passed else 'failed' if supported else 'insufficient')

def score(lines,frame,sheet_of,audit=False):
    import hashlib
    rows=[]
    for sheet,offers in sorted(frame.items()):
        fit={l:ws for l,ws in lines.items() if sheet_of[l]!=sheet}
        model=Rivals(fit,audit)
        for width,*pair in offers:
            for locus,i,n in pair:
                pieces=lines[locus][i:i+n]
                s=''.join(pieces)
                assert len(s)==width and len(pieces)==n
                slot,alt=slot_reader(s)
                pred=model.predict(s)
                gold=len(pieces[0]) if n==2 else 0
                rows.append(dict(sheet=str(sheet),locus=locus,index=i,known=s in model.stock,
                    input_id=hashlib.sha256(s.encode()).hexdigest(),gold=gold,slot=slot,alternatives=alt,
                    cross=bool(gold and gold not in convert(s)[1]),**pred))
    return rows,assess(rows)
