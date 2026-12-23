"""E1108 conservative saved-line adapter and fixed odds transport law."""
from collections import Counter, defaultdict
from fractions import Fraction
from math import fsum, log2
import random

FORBIDDEN={'=','~','&','/','!'}

def boundary_rows(lines,representation):
    if representation not in ('EVA','STA'):
        raise ValueError(representation)
    yunit,qunit=('y','q') if representation=='EVA' else ('A2','D1')
    by_page=defaultdict(dict)
    for row in lines:
        page,number=row['locus_id'].rsplit('.',1)
        if page!=row['page'] or not number.isdecimal():
            raise ValueError('Invalid locus identity')
        number=int(number)
        if number in by_page[page]:
            raise ValueError('Duplicate numeric locus')
        if row['split']!='train' or row['locus_type'] not in ('P0','P1') or row['locator'] in FORBIDDEN:
            raise ValueError('Unadmitted line')
        by_page[page][number]=row
    events=[]
    ledger=[]
    def units(row):
        return [tuple(w) for w in (row['tokens'] if representation=='EVA' else row['units'])]
    def emit(a,b,ai,bi,kind):
        wa,wb=units(a)[ai],units(b)[bi]
        if not wa or not wb:
            raise ValueError('Empty boundary word')
        events.append(dict(kind=kind,group=a['folio_group'],page=a['page'],a_locus=a['locus_id'],b_locus=b['locus_id'],
             a_index=ai,b_index=bi,c=(min(3,len(wa)),min(3,len(wb))),b=wa[-1]==yunit,q=wb[0]==qunit))
    for page,numbers in sorted(by_page.items()):
        for number,a in sorted(numbers.items()):
            words=units(a)
            if len(words)<3 or any(not w for w in words):
                raise ValueError('Invalid strict line')
            for index in range(1,len(words)):
                emit(a,a,index-1,index,'within')
            other=numbers.get(number+1)
            reason=None
            if other is None:
                reason='no_eligible_consecutive_next'
            elif other['folio_group']!=a['folio_group'] or other['source_sha256']!=a['source_sha256']:
                raise ValueError('Source/group mismatch')
            elif other['source_line_start']<=a['source_line_end']:
                raise ValueError('Contradictory original source order')
            elif a['paragraph_end'] or other['paragraph_start']:
                reason='paragraph_boundary'
            if reason is None:
                emit(a,other,len(words)-1,0,'cross')
            ledger.append(dict(page=page,locus=a['locus_id'],group=a['folio_group'],
                next_locus=other['locus_id'] if other else None,eligible=reason is None,reason=reason))
    return events,ledger

class BinaryLaw:
    def __init__(self,rows):
        self.n=len(rows)
        if self.n==0:
            raise ValueError('Empty fitting boundary type')
        self.k=sum(r['q'] for r in rows)
        self.base=Fraction(2*self.k+1,2*self.n+2)
        self.c=defaultdict(Counter)
        self.cb=defaultdict(Counter)
        for row in rows:
            context=tuple(row['c'])
            self.c[context][row['q']]+=1
            self.cb[context,row['b']][row['q']]+=1

    def probability(self,c,b=None):
        c=tuple(c)
        counts=self.c.get(c,{})
        p=(counts.get(True,0)+20*self.base)/(sum(counts.values())+20)
        if b is None:
            return p
        counts=self.cb.get((c,b),{})
        return (counts.get(True,0)+20*p)/(sum(counts.values())+20)

    def snapshot(self):
        return dict(n=self.n,k=self.k,contexts=[dict(c=c,counts=dict((str(int(k)),v) for k,v in counts.items()))
            for c,counts in sorted(self.c.items())],binary_contexts=[dict(c=c,b=b,counts=dict((str(int(k)),v) for k,v in counts.items()))
            for (c,b),counts in sorted(self.cb.items())])

def transport(base,conditional,pooled):
    if not all(0<p<1 for p in (base,conditional,pooled)):
        raise ValueError('Invalid interior probabilities')
    odds_ratio=conditional*(1-pooled)/((1-conditional)*pooled)
    return base*odds_ratio/(1-base+base*odds_ratio)

class ResetComparison:
    def __init__(self,rows):
        self.within=BinaryLaw([r for r in rows if r['kind']=='within'])
        self.cross=BinaryLaw([r for r in rows if r['kind']=='cross'])

    def probabilities(self,row):
        c,b=row['c'],row['b']
        pooled=self.within.probability(c)
        coupled=self.within.probability(c,b)
        if row['kind']=='within':
            return dict(RESET=pooled,CONTINUE=coupled,ADAPT=coupled)
        base=self.cross.probability(c)
        return dict(RESET=base,CONTINUE=transport(base,coupled,pooled),ADAPT=self.cross.probability(c,b))

def summarize(events):
    result={}
    pairs={'continue_over_reset':('RESET','CONTINUE'),
           'adapt_over_reset':('RESET','ADAPT'),'continue_over_adapt':('ADAPT','CONTINUE')}
    for kind in ('within','cross'):
        rows=[r for r in events if r['kind']==kind]
        grouped=[]
        for group in sorted({r['group'] for r in rows}):
            subset=[r for r in rows if r['group']==group]
            losses={m:fsum(-log2(r['p'][m]) for r in subset)/len(subset) for m in ('RESET','CONTINUE','ADAPT')}
            grouped.append(dict(group=group,n=len(subset),losses=losses,
                gains={name:losses[a]-losses[b] for name,(a,b) in pairs.items()}))
        gains={name:[] for name in pairs}
        rng=random.Random(1108)
        for _ in range(2000):
            chosen=[grouped[rng.randrange(len(grouped))] for _ in grouped]
            for name in pairs:
                gains[name].append(fsum(r['gains'][name] for r in chosen)/len(chosen))
        summary={}
        for name,(a,b) in pairs.items():
            ordered=sorted(gains[name])
            def quantile(q):
                index=q*1999;lo=int(index)
                return ordered[lo]+(index-lo)*(ordered[lo+1]-ordered[lo])
            summary[name]=dict(equal_group=fsum(r['gains'][name] for r in grouped)/len(grouped),
                token=fsum(log2(r['p'][b]/r['p'][a]) for r in rows)/len(rows),
                bootstrap_low=quantile(.025),bootstrap_high=quantile(.975))
        result[kind]=dict(n=len(rows),groups=grouped,gains=summary,
            counts=dict(y=sum(r['b'] for r in rows),q=sum(r['q'] for r in rows),yq=sum(r['b'] and r['q'] for r in rows)),
            fold_gains=[dict(fold=f,n=sum(r['fold']==f for r in rows),
                gains={name:fsum(log2(r['p'][b]/r['p'][a]) for r in rows if r['fold']==f)/sum(r['fold']==f for r in rows)
                       for name,(a,b) in pairs.items()}) for f in range(5)])
    return result
