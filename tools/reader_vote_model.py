"""Pure three-way predictor. Labels are passed only for references outside the held sheet."""
from collections import Counter
from fractions import Fraction as F
from math import prod
import re

LABELS=('IT','ZL','neither')
UNIT=re.compile(r'ckh|cth|cph|cfh|ch|sh|.')
def compare_word(it,zl,rendered):
    a,b=UNIT.findall(it),UNIT.findall(zl)
    assert len(a)==len(b)
    i,= [j for j,(x,y) in enumerate(zip(a,b)) if x!=y]
    if rendered is None:
        return None
    g=UNIT.findall(rendered)
    if len(g)!=len(a) or g[:i]!=a[:i] or g[i+1:]!=a[i+1:]:
        return None
    return 'IT' if g[i]==a[i] else 'ZL' if g[i]==b[i] else 'neither'

def features(row,book,excluded):
    a,b=UNIT.findall(row['IT']),UNIT.findall(row['ZL'])
    i,=[j for j,(x,y) in enumerate(zip(a,b)) if x!=y]
    counts=[sum(c.get(row[w],0) for s,c in book.items() if s not in excluded) for w in ('IT','ZL')]
    favor=(counts[0]>counts[1])-(counts[0]<counts[1])
    position='edge' if i in (0,len(a)-1) else 'interior'
    return (a[i],b[i]),(favor,position)

def winners(p):
    return [k for k,x in p.items() if x==max(p.values())]

def predict(query,fit,book):
    h=query['sheet']
    assert all(r['sheet']!=h for r,y in fit)
    cls,feat=features(query,book,{h})
    global_y=Counter()
    by_class=Counter()
    by_feature=[Counter(),Counter()]
    for r,y in fit:
        if y not in LABELS:continue
        c,f=features(r,book,{h,r['sheet']})
        global_y[y]+=1
        if c==cls:by_class[y]+=1
        for j in (0,1):
            if f[j]==feat[j]:by_feature[j][y]+=1
    base={y:F(by_class[y]+3*F(global_y[y]+1,global_y.total()+3),by_class.total()+3) for y in LABELS}
    raw={y:base[y]*prod(F(by_feature[j][y]+1,global_y[y]+k) for j,k in enumerate((3,2))) for y in LABELS}
    p={y:v/sum(raw.values()) for y,v in raw.items()}
    win=winners(p)
    call=win[0] if len(win)==1 and p[win[0]]>=F(1,2) else None
    return {'call':call,'class_tie':winners(base),'confidence':str(max(p.values()))}

def summarize(pred,truth):
    assert pred.keys()==truth.keys()
    sheets=sorted({s for s,_ in pred.values()})
    rows={}
    for s in sheets:
        vals={k:F(0) for k in ['context','class','uniform',*LABELS]}
        calls=correct=wrong=unknown=0
        n=0
        for i,(sheet,p) in pred.items():
            if sheet!=s:continue
            n+=1
            y=truth[i]
            unknown+=y is None
            if p['call'] is None:continue
            calls+=1
            correct+=p['call']==y
            wrong+=y is not None and p['call']!=y
            vals['context']+=int(p['call']==y)
            vals['uniform']+=F(int(y in ('IT','ZL')),2)
            vals['class']+=F(int(y in p['class_tie']),len(p['class_tie']))
            for w in LABELS:vals[w]+=int(y==w)
        rows[s]={'n':n,'calls':calls,'correct':correct,'wrong':wrong,'unresolved':unknown,
                 'scores':{k:str(v/n) for k,v in vals.items()}}
    def diff(included):
        mean={k:sum(F(rows[s]['scores'][k]) for s in included)/len(included) for k in rows[included[0]]['scores']}
        return mean['context']-max(v for k,v in mean.items() if k!='context')
    delta=diff(sheets)
    loo={s:str(diff([x for x in sheets if x!=s])) for s in sheets} if len(sheets)>1 else {}
    called=sum(r['calls'] for r in rows.values())
    usable=sum(y is not None for y in truth.values())
    full=len(truth)
    support=called*2>=full and usable*2>=full and sum(r['correct']>0 for r in rows.values())>=2
    decision='finite_panel_gain' if support and delta>=F(1,20) and loo and min(map(F,loo.values()))>0 else 'criterion_not_met'
    return dict(sheets=rows,delta=str(delta),leave_one_sheet_out=loo,calls=called,usable=usable,total=full,decision=decision)

