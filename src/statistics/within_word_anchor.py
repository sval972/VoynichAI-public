"""Word-scoped onset register versus one extra recent glyph; no source I/O."""
from collections import Counter,defaultdict
from fractions import Fraction as F
import math,re
import numpy as np
ALPHABET=tuple('abcdefghijklmnopqrstuvxyz')
KINDS=('P','M1','LOCAL','ONSET','RECENT')
PARENTS=dict(P=None,M1='P',LOCAL='M1',ONSET='LOCAL',RECENT='LOCAL')

def frame(rows,split,view):
    assert (len(rows),len({r['group'] for r in rows}))=={'ZL_EVA':(682,43),'IT_EVA':(1575,45)}[view]
    assert len({r['source_index'] for r in rows})==len({r['locus'] for r in rows})==len(rows)
    out=[];folds={}
    for r in sorted(rows,key=lambda r:r['source_index']):
        assert split[r['group']]['split']=='train' and r['page'] in split[r['group']]['pages']
        assert type(r['source_index'])is int and r['source_index']>=0 and type(r['fold'])is int and 0<=r['fold']<5
        assert r['group'] not in folds or folds[r['group']]==r['fold'];folds[r['group']]=r['fold']
        ws=r['line'].split(' ');assert 3<=len(ws)==r['K']<=64 and all(ws) and len(r['line'])<=4096
        assert sum(map(len,ws))==r['glyphs'] and set(r['line'])<=set(ALPHABET)|{' '}
        out.append({k:r[k] for k in ('source_index','locus','page','group','fold','line','K','glyphs')})
    return out

def events(rows,oracle=False):
    out=[];words=[]
    for r in rows:
        ws=re.findall(r'[^ ]+',r['line']) if oracle else r['line'].split(' ')
        for i,w in enumerate(ws):
            role='FIRST' if i==0 else 'LAST' if i==len(ws)-1 else 'INTERIOR'
            identity={k:r[k] for k in ('source_index','locus','page','group','fold')}
            words.append(dict(identity,word_index=i,word=w,targets=max(0,len(w)-4)))
            for j in range(4,len(w)):
                if oracle:
                    prefix=w[:j];pos=[role,6 if len(prefix)>=6 else len(prefix),2 if len(w)-j>=3 else len(w)-j-1]
                    first=prefix[:1];remote=prefix[-3];pair=list(prefix[-2:])
                else:pos=[role,min(j,6),min(len(w)-j-1,2)];first=w[0];remote=w[j-3];pair=list(w[j-2:j])
                out.append(dict(identity,word_index=i,word=w,index=j,y=w[j],position=pos,local=pair,onset=first,recent=remote))
    vocab={f:set(x['word'] for x in words if x['fold']!=f) for f in range(5)}
    for e in out:e['novel']=e['word'] not in vocab[e['fold']]
    return out,words,vocab

def key(kind,e):
    p=tuple(e['position'])
    if kind=='P':return p
    if kind=='M1':return (*p,e['local'][-1])
    if kind=='LOCAL':return (*p,*e['local'])
    if kind in ('ONSET','RECENT'):return (*p,*e['local'],e[kind.lower()])
    raise ValueError(kind)

class Model:
    def __init__(self,fit):
        self.pooled=Counter();self.tables={k:defaultdict(Counter) for k in KINDS};self.cache={}
        for e in fit:
            self.pooled[e['y']]+=1
            for k in KINDS:self.tables[k][key(k,e)][e['y']]+=1
        assert self.pooled
    def probability(self,k,e,y=None):
        y=e['y'] if y is None else y;ck=(k,key(k,e),y)
        if ck in self.cache:return self.cache[ck]
        p=F(2*self.pooled[y]+1,2*sum(self.pooled.values())+len(ALPHABET)) if PARENTS[k] is None else self.probability(PARENTS[k],e,y)
        c=self.tables[k].get(key(k,e),{});p=(c.get(y,0)+20*p)/(sum(c.values())+20);self.cache[ck]=p;return p
    def snapshot(self):
        return dict(pooled=dict(self.pooled),tables={k:[dict(key=list(ctx),counts=dict(c)) for ctx,c in sorted(t.items())] for k,t in self.tables.items()})

class Oracle:
    def __init__(self,fit):
        self.counts=Counter();self.totals=Counter();self.pooled=Counter(e['y'] for e in fit);self.cache={}
        assert self.pooled
        for e in fit:
            for k in KINDS:
                ctx=self.context(k,e);self.counts[k,ctx,e['y']]+=1;self.totals[k,ctx]+=1
    @staticmethod
    def context(k,e):
        role,absolute,remaining=e['position'];a,b=e['local'];base=(role,absolute,remaining)
        return base if k=='P' else base+(b,) if k=='M1' else base+(a,b) if k=='LOCAL' else base+(a,b,e['onset'] if k=='ONSET' else e['recent'])
    def probability(self,k,e,y=None):
        y=e['y'] if y is None else y;ck=(k,self.context(k,e),y)
        if ck in self.cache:return self.cache[ck]
        p=(F(self.pooled[y])+F(1,2))/(sum(self.pooled.values())+F(len(ALPHABET),2))
        sequence=['P'] if k=='P' else ['P','M1'] if k=='M1' else ['P','M1','LOCAL'] if k=='LOCAL' else ['P','M1','LOCAL',k]
        for level in sequence:
            ctx=self.context(level,e);p=F(self.counts[level,ctx,y]+20*p,self.totals[level,ctx]+20)
        self.cache[ck]=p;return p
    def snapshot(self):
        tables={}
        for k in KINDS:
            rr=[]
            for name,ctx in sorted(self.totals):
                if name!=k:continue
                rr.append(dict(key=list(ctx),counts={y:self.counts[k,ctx,y] for y in ALPHABET if self.counts[k,ctx,y]}))
            tables[k]=rr
        return dict(pooled=dict(self.pooled),tables=tables)

def support(ee):
    out={}
    for mask in ('ALL','NOVEL'):
        rr=ee if mask=='ALL' else [e for e in ee if e['novel']];n=len(rr);g=len({e['group'] for e in rr})
        out[mask]=dict(events=n,groups=g,ready=n>=(1000 if mask=='ALL' else 250) and g>=(20 if mask=='ALL' else 10))
    out['fit_events_per_fold']={str(f):sum(e['fold']!=f for e in ee) for f in range(5)}
    out['ready']=all(out[m]['ready'] for m in ('ALL','NOVEL')) and min(out['fit_events_per_fold'].values())>0
    return out

def predict(ee,words,vocab,oracle=False,budget=lambda:None):
    result=[];fits=[]
    for fold in range(5):
        fit=[e for e in ee if e['fold']!=fold];query=[e for e in ee if e['fold']==fold]
        fg=sorted({w['group'] for w in words if w['fold']!=fold});qg=sorted({w['group'] for w in words if w['fold']==fold});assert not set(fg)&set(qg)
        model=(Oracle if oracle else Model)(fit);snapshot=model.snapshot()
        fits.append(dict(fold=fold,fit_groups=fg,query_groups=qg,fit_word_types=sorted(vocab[fold]),fit_events=len(fit),snapshot=snapshot,contexts={k:len(snapshot['tables'][k]) for k in KINDS},nonzero_cells={k:sum(len(r['counts']) for r in snapshot['tables'][k]) for k in KINDS}))
        for e in query:
            ps={k:model.probability(k,e) for k in ('LOCAL','ONSET','RECENT')};assert all(0<p<=1 for p in ps.values())
            result.append(dict(e,p={k:str(p) for k,p in ps.items()},bits={k:-math.log2(float(p)) for k,p in ps.items()}))
        budget()
    return sorted(result,key=lambda e:(e['source_index'],e['word_index'],e['index'])),fits

def summarize(predicted,allgroups,seed,oracle=False):
    gg=sorted(allgroups);rng=np.random.Generator(np.random.PCG64(seed));indices=rng.integers(0,len(gg),size=(2000,len(gg)));records={}
    for mask in ('ALL','NOVEL'):
        rows=predicted if mask=='ALL' else [e for e in predicted if e['novel']];by={g:[e for e in rows if e['group']==g] for g in gg};groups=[]
        for g in gg:
            rr=by[g];groups.append(dict(group=g,events=len(rr),bits={k:math.fsum(e['bits'][k] for e in rr) for k in ('LOCAL','ONSET','RECENT')}))
        n=sum(g['events'] for g in groups);assert n>0;contrasts={}
        for base,margin in [('LOCAL',.01),('RECENT',.005)]:
            ds=[g['bits'][base]-g['bits']['ONSET'] for g in groups];mean=math.fsum(ds)/n;draws=[]
            for ix in indices:
                denom=sum(groups[i]['events'] for i in ix)
                if denom==0:raise RuntimeError('All-zero bootstrap denominator/no redraw')
                draws.append(math.fsum(ds[i] for i in ix)/denom)
            if oracle:
                ss=sorted(draws)
                def q(p):
                    x=(len(ss)-1)*p;i=int(x);return ss[i]+(ss[min(i+1,len(ss)-1)]-ss[i])*(x-i)
                low,high=q(.025),q(.975)
            else:low,high=map(float,np.quantile(draws,[.025,.975],method='linear'))
            contrasts['ONSET_over_'+base]=dict(gain=mean,lower=low,upper=high,margin=margin,passes=mean>=margin and low>0,draws=draws)
        records[mask]=dict(groups=groups,events=n,contrasts=contrasts)
    return dict(group_order=gg,indices=indices.tolist(),masks=records)

def decision(results):
    return 'UNSEEN_WORD_ANCHOR_CRITERION_MET' if len(results)==2 and all(c['passes'] for r in results.values() for m in r['masks'].values() for c in m['contrasts'].values()) else 'ANCHOR_CRITERION_NOT_MET'
