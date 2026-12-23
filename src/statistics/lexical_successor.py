"""Static word successors and a post-mixture, posterior-matched initial control."""
from collections import Counter,defaultdict
from math import log,exp,fsum,isfinite
import numpy as np
from src.statistics.wholeword_cache import WordKernel
ALPHABET=tuple('abcdefghijklmnopqrstuvxyz');ALPHA=20
CONTRASTS=('LEXICAL_over_FREQUENCY','LEXICAL_over_FIRST_MATCHED','LEXICAL_over_FULL')

def lse(values):
    values=list(values);m=max(values)
    return m+log(fsum(exp(v-m) for v in values))

class Tables:
    def __init__(self,freq,pairs,memberships=()):
        self.freq={r:Counter(freq.get(r,{})) for r in ('BODY','LAST')};self.pairs={k:Counter(v) for k,v in pairs.items()};self.memberships=list(memberships)
        self.nt={r:sum(c.values()) for r,c in self.freq.items()};self.np={k:sum(c.values()) for k,c in self.pairs.items()}
        self.ft={r:Counter() for r in self.freq};self.fp={k:Counter() for k in self.pairs}
        for r,c in self.freq.items():
            for w,n in c.items():assert w and type(n)is int and n>0;self.ft[r][w[0]]+=n
        for k,c in self.pairs.items():
            for w,n in c.items():assert w and type(n)is int and n>0;self.fp[k][w[0]]+=n
        assert sum(self.nt.values())==sum(self.np.values())
    def snapshot(self):
        return dict(freq={r:dict(sorted(c.items())) for r,c in self.freq.items()},pairs=[dict(role=r,previous=u,counts=dict(sorted(c.items()))) for (r,u),c in sorted(self.pairs.items())],memberships=self.memberships)

def fit(rows,groups,fold):
    freq=defaultdict(Counter);pairs=defaultdict(Counter);members=[]
    for r in rows:
        if r['group'] not in groups:continue
        assert r['fold']!=fold;ws=r['line'].split(' ');members.append({k:r[k] for k in ('source_index','locus','group','fold')})
        for i,w in enumerate(ws[1:],1):
            role='LAST' if i==len(ws)-1 else 'BODY';freq[role][w]+=1;pairs[role,ws[i-1]][w]+=1
    return Tables(freq,pairs,members)

class Kernel:
    def __init__(self,snapshot,deadline=None):
        self.core=WordKernel(snapshot);self.alphabet=tuple(self.core.engine.gs);self.first_cache={}
    def word_log(self,w,m,previous):return self.core.word_log(w,m,previous)
    def first_probs(self,m,previous):
        key=m,previous
        if key not in self.first_cache:
            e=self.core.engine;e.ensure(m);a=0 if previous is None else 1;p=e.first if previous is None else e.jump[self.core.ids[previous]];v=p*e.hs[m][a];self.first_cache[key]=(v/float(v.sum())).tolist()
        return self.first_cache[key]

class State:
    def __init__(self,tables,kernels,prior_A):
        self.t=tables;self.kernels=list(kernels);self.alphabet=tuple(kernels[0].alphabet);assert all(tuple(k.alphabet)==self.alphabet for k in kernels)
        p=float(prior_A);assert 0<p<1;self.prior=[log(p),log(1-p)];self.f=self.prior[:];self.l=self.prior[:];self.b=self.prior[:];self.products={m:[0.,0.] for m in ('FREQUENCY','LEXICAL','FULL')}
    def predict(self,w,m,previous_word):
        assert w and set(w)<=set(self.alphabet);previous=None if previous_word is None else previous_word[-1];role='FIRST' if previous_word is None else 'LAST' if m==1 else 'BODY';j=self.alphabet.index(w[0])
        base=[k.word_log(w,m,previous) for k in self.kernels];first=[k.first_probs(m,previous) for k in self.kernels]
        if role=='FIRST':nt=npair=ct=cp=0;tf={};pf={}
        else:
            key=role,previous_word;nt=self.t.nt[role];ct=self.t.freq[role].get(w,0);tf=self.t.ft[role];npair=self.t.np.get(key,0);cp=self.t.pairs.get(key,{}).get(w,0);pf=self.t.fp.get(key,{})
        ds=[];ls=[];d_first=[];l_first=[]
        for b,a in zip(base,first):
            if role=='FIRST':d=b;df=list(a)
            else:d=float(np.logaddexp(log(ct) if ct else -np.inf,log(ALPHA)+b))-log(nt+ALPHA);df=[(tf.get(u,0)+ALPHA*p)/(nt+ALPHA) for u,p in zip(self.alphabet,a)]
            l=float(np.logaddexp(log(cp) if cp else -np.inf,log(ALPHA)+d))-log(npair+ALPHA)
            lf=[(pf.get(u,0)+ALPHA*p)/(npair+ALPHA) for u,p in zip(self.alphabet,df)];ds.append(d);ls.append(l);d_first.append(df);l_first.append(lf)
        wf=[exp(v) for v in self.f];wl=[exp(v) for v in self.l]
        shadow=lse(self.l[c]+ds[c] for c in range(2));sf=[fsum(wl[c]*d_first[c][i] for c in range(2)) for i in range(len(self.alphabet))]
        lf=[(pf.get(u,0)+ALPHA*sf[i])/(npair+ALPHA) for i,u in enumerate(self.alphabet)]
        lexical=float(np.logaddexp(log(cp) if cp else -np.inf,log(ALPHA)+shadow))-log(npair+ALPHA)
        frequency=lse(self.f[c]+ds[c] for c in range(2));matched=shadow+log(lf[j])-log(sf[j]);logs=dict(FREQUENCY=frequency,LEXICAL=lexical,FIRST_MATCHED=matched,FULL=lse(self.b[c]+base[c] for c in range(2)))
        assert all(isfinite(v) and v<=1e-9 for v in logs.values())
        assert max(abs(fsum(v)-1) for v in [*first,*d_first,*l_first,sf,lf])<=1e-11 and min(*sf,*lf)>0
        assert abs(lexical-lse(self.l[c]+ls[c] for c in range(2)))<=1e-9
        assert max(abs(lf[i]-fsum(wl[c]*l_first[c][i] for c in range(2))) for i in range(len(lf)))<=1e-11
        if not npair:assert abs(lexical-matched)<=1e-9
        return dict(word=w,remaining_words=m,previous_word=previous_word,role=role,frequency_total=nt,frequency_word_count=ct,successor_total=npair,successor_word_count=cp,base_component_logs=base,frequency_component_logs=ds,lexical_component_logs=ls,frequency_filter_log_weights_before=self.f[:],lexical_filter_log_weights_before=self.l[:],full_filter_log_weights_before=self.b[:],frequency_filter_probabilities_before=wf,lexical_filter_probabilities_before=wl,full_filter_probabilities_before=[exp(v) for v in self.b],shadow_first_probabilities=sf,lexical_first_probabilities=lf,logp=logs,body_gain_cancellation_residual=(lexical-matched)-((lexical-log(lf[j]))-(shadow-log(sf[j]))))
    def observe(self,record):
        for mode,attr,field in [('FREQUENCY','f','frequency_component_logs'),('LEXICAL','l','lexical_component_logs'),('FULL','b','base_component_logs')]:
            values=[a+b for a,b in zip(getattr(self,attr),record[field])];normal=lse(values);setattr(self,attr,[v-normal for v in values]);self.products[mode]=[a+b for a,b in zip(self.products[mode],record[field])]
    def joint_logs(self):return {m:lse(self.prior[c]+vs[c] for c in range(2)) for m,vs in self.products.items()}

def bootstrap(groups,seed):
    ix=np.random.Generator(np.random.PCG64(seed)).integers(0,len(groups),size=(2000,len(groups)));summary={};draws={}
    for c in CONTRASTS:
        values=np.array([g['gains_bits'][c]/g['words'] for g in groups]);ds=values[ix].mean(axis=1);draws[c]=ds.tolist();summary[c]=dict(mean=float(values.mean()),low=float(np.quantile(ds,.025,method='linear')),high=float(np.quantile(ds,.975,method='linear')),pooled=fsum(g['gains_bits'][c] for g in groups)/sum(g['words'] for g in groups),negative_groups=int(sum(values<0)))
    return dict(summary=summary,indices=ix.tolist(),draws=draws)

def decision(configs):
    return 'LEXICAL_SUCCESSOR_CRITERION_MET' if len(configs)==2 and all(x['summary'][c]['mean']>m and x['summary'][c]['low']>0 for x in configs for c,m in zip(CONTRASTS,(.01,.005,.01))) else 'CRITERION_NOT_MET'
