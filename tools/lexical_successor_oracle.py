"""Independent pair traversal, scalar word mixtures and direct initial projection."""
from collections import Counter
from itertools import groupby
from math import log,exp,fsum,log1p,isfinite
import numpy as np
from tools.E1133_word_oracle import WordOracle,mixture_log

def total_log(vs):
    vs=list(vs);hi=max(vs);return hi+log(fsum(exp(v-hi) for v in vs))

class Tables:
    def __init__(self,freq,pairs,memberships=()):
        self.freq={r:dict(freq.get(r,{})) for r in ('BODY','LAST')};self.pairs={k:dict(c) for k,c in pairs.items()};self.memberships=list(memberships)
        self.nt={r:sum(c.values()) for r,c in self.freq.items()};self.np={k:sum(c.values()) for k,c in self.pairs.items()}
        assert sum(self.nt.values())==sum(self.np.values())
        self.ft={r:self.initials(c) for r,c in self.freq.items()};self.fp={k:self.initials(c) for k,c in self.pairs.items()}
    def snapshot(self):return dict(freq={r:dict(sorted(c.items())) for r,c in self.freq.items()},pairs=[dict(role=r,previous=u,counts=dict(sorted(c.items()))) for (r,u),c in sorted(self.pairs.items())],memberships=self.memberships)
    def initials(self,c):return {u:sum(n for w,n in c.items() if w.startswith(u)) for u in {w[0] for w in c}}

def fit(rows,groups,fold):
    events=[];members=[]
    for r in rows:
        if r['group'] not in groups:continue
        assert r['fold']!=fold;ws=r['line'].split(' ');members.append({k:r[k] for k in ('source_index','locus','group','fold')})
        for i,(a,b) in enumerate(zip(ws,ws[1:])):events.append(('LAST' if i+2==len(ws) else 'BODY',a,b))
    freq={r:dict(Counter(w for rr,a,w in events if rr==r)) for r in ('BODY','LAST')};pairs={}
    for key,selected in groupby(sorted(events),key=lambda x:x[:2]):pairs[key]=dict(Counter(w for r,a,w in selected))
    return Tables(freq,pairs,members)

class Kernel:
    def __init__(self,snapshot,deadline=None):
        self.core=WordOracle(snapshot,deadline);self.alphabet=tuple(self.core.h.gs);self.cache={}
    def word_log(self,w,m,previous):return self.core.word_log(w,m,previous)
    def first_probs(self,m,previous):
        key=m,previous
        if key not in self.cache:
            h=self.core.h;h.ensure(m);prior=self.core.law.first if previous is None else self.core.law.row((previous,' '));a=0 if previous is None else 1;ws=[float(prior[u])*float(h.hs[m][a,self.core.ids[u]]) for u in self.alphabet];normal=fsum(ws);self.cache[key]=[x/normal for x in ws]
        return self.cache[key]

class State:
    def __init__(self,tables,kernels,prior_A):
        self.t=tables;self.kernels=list(kernels);self.alphabet=tuple(kernels[0].alphabet);p=float(prior_A);assert 0<p<1;self.prior=[log(p),log1p(-p)];self.f=self.prior[:];self.l=self.prior[:];self.b=self.prior[:];self.products={m:[0.,0.] for m in ('FREQUENCY','LEXICAL','FULL')}
    def predict(self,w,m,previous_word):
        previous=previous_word[-1] if previous_word is not None else None;role='FIRST' if previous is None else ('BODY' if m>1 else 'LAST');j=self.alphabet.index(w[0]);base=[];ds=[];ls=[];dfs=[];lfs=[]
        global_counts={} if role=='FIRST' else self.t.freq[role];local_counts={} if role=='FIRST' else self.t.pairs.get((role,previous_word),{});nt=0 if role=='FIRST' else self.t.nt[role];npair=0 if role=='FIRST' else self.t.np.get((role,previous_word),0);ct=global_counts.get(w,0);cp=local_counts.get(w,0);tf={} if role=='FIRST' else self.t.ft[role];pf={} if role=='FIRST' else self.t.fp.get((role,previous_word),{})
        for kernel in self.kernels:
            b=kernel.word_log(w,m,previous);initial=kernel.first_probs(m,previous);d=mixture_log(ct,nt,b);l=mixture_log(cp,npair,d)
            df=[(tf.get(u,0)+20*p)/(nt+20) for u,p in zip(self.alphabet,initial)];lf=[(pf.get(u,0)+20*p)/(npair+20) for u,p in zip(self.alphabet,df)];base.append(b);ds.append(d);ls.append(l);dfs.append(df);lfs.append(lf)
        wf=[exp(x) for x in self.f];wl=[exp(x) for x in self.l];shadow=total_log(self.l[c]+ds[c] for c in (0,1));sf=[fsum(wl[c]*dfs[c][i] for c in (0,1)) for i in range(len(self.alphabet))];lf=[fsum(wl[c]*lfs[c][i] for c in (0,1)) for i in range(len(self.alphabet))]
        lexical=total_log(self.l[c]+ls[c] for c in (0,1));frequency=total_log(self.f[c]+ds[c] for c in (0,1));matched=shadow+log(lf[j]/sf[j]);logs=dict(FREQUENCY=frequency,LEXICAL=lexical,FIRST_MATCHED=matched,FULL=total_log(self.b[c]+base[c] for c in (0,1)))
        assert all(isfinite(v) and v<=1e-9 for v in logs.values()) and max(abs(fsum(x)-1) for x in (sf,lf))<=1e-11
        if not npair:assert abs(lexical-matched)<=1e-9
        return dict(word=w,remaining_words=m,previous_word=previous_word,role=role,frequency_total=nt,frequency_word_count=ct,successor_total=npair,successor_word_count=cp,base_component_logs=base,frequency_component_logs=ds,lexical_component_logs=ls,frequency_filter_log_weights_before=self.f[:],lexical_filter_log_weights_before=self.l[:],full_filter_log_weights_before=self.b[:],frequency_filter_probabilities_before=wf,lexical_filter_probabilities_before=wl,full_filter_probabilities_before=[exp(x) for x in self.b],shadow_first_probabilities=sf,lexical_first_probabilities=lf,logp=logs,body_gain_cancellation_residual=(lexical-matched)-((lexical-log(lf[j]))-(shadow-log(sf[j]))))
    def observe(self,record):
        for mode,attr,field in [('FREQUENCY','f','frequency_component_logs'),('LEXICAL','l','lexical_component_logs'),('FULL','b','base_component_logs')]:
            values=[x+y for x,y in zip(getattr(self,attr),record[field])];z=total_log(values);setattr(self,attr,[x-z for x in values]);self.products[mode]=[x+y for x,y in zip(self.products[mode],record[field])]
    def joint_logs(self):return {m:total_log(self.prior[c]+vs[c] for c in (0,1)) for m,vs in self.products.items()}

def bootstrap(groups,seed):
    ix=np.random.Generator(np.random.PCG64(seed)).integers(0,len(groups),size=(2000,len(groups)));summary={};draws={}
    for contrast in ('LEXICAL_over_FREQUENCY','LEXICAL_over_FIRST_MATCHED','LEXICAL_over_FULL'):
        values=[g['gains_bits'][contrast]/g['words'] for g in groups];ds=[fsum(values[i] for i in row)/len(row) for row in ix];ss=sorted(ds)
        def quantile(p):
            h=(len(ss)-1)*p;i=int(h);return ss[i]+(ss[min(i+1,len(ss)-1)]-ss[i])*(h-i)
        draws[contrast]=ds;summary[contrast]=dict(mean=fsum(values)/len(values),low=quantile(.025),high=quantile(.975),pooled=fsum(g['gains_bits'][contrast] for g in groups)/sum(g['words'] for g in groups),negative_groups=sum(v<0 for v in values))
    return dict(summary=summary,indices=ix.tolist(),draws=draws)
