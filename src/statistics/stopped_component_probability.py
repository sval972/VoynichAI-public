"""Proper zero-loss IID component channel; no observed plaintext length input.

This abstraction is NOT the likelihood of a randomized finite codeword deck.
EOS is part of the source model. The unused terminal arity draw is marginalized.
Viterbi returns a labelled unit/option path, not the mode of complete texts.
"""
from fractions import Fraction as F
from collections import defaultdict

BOS, EOS = '^', '$'


class StoppedComponentProbability:
    def __init__(self, rows, book, rho=F(1,2), key=None):
        self.alphabet=tuple(sorted(set(rows[BOS])-{EOS}))
        if not self.alphabet or any(len(c)!=1 or c in (BOS,EOS) for c in self.alphabet):
            raise ValueError('nonempty single-character source alphabet required')
        if set(rows)!=set(self.alphabet)|{BOS}: raise ValueError('all source contexts required')
        self.rows={ctx:{c:F(p) for c,p in row.items()} for ctx,row in rows.items()}
        for row in self.rows.values():
            if set(row)!=set(self.alphabet)|{EOS} or any(p<0 for p in row.values()) or sum(row.values())!=1 or row[EOS]<=0:
                raise ValueError('normalized nonnegative rows with positive EOS required')
        self.rho=F(rho)
        if not 0<=self.rho<=1: raise ValueError('rho outside [0,1]')
        self.theta=1-self.rho
        key=tuple(key) if key is not None else self.alphabet
        if len(key)!=len(self.alphabet) or set(key)!=set(self.alphabet): raise ValueError('bijective label key required')
        self.key=key; self.labels=dict(zip(self.alphabet,key))
        units=set(self.alphabet)|{a+b for a in self.alphabet for b in self.alphabet}
        if set(book)!=units: raise ValueError('complete single/pair book required')
        self.book={u:tuple(words) for u,words in book.items()}
        if any(not words or any(not isinstance(w,str) or not w for w in words) for words in self.book.values()):
            raise ValueError('nonempty labelled codeword options required')
        self.units=tuple(sorted(units))

    def options(self, unit):
        return self.book[''.join(self.labels[c] for c in unit)]

    def kernel(self, ctx):
        """Explicit row: (emission, next-context-or-None, canonical-unit, option, mass)."""
        out=[('',None,'',None,self.rows[ctx][EOS])]
        for a in self.alphabet:
            pa=self.rows[ctx][a]
            for index,w in enumerate(self.options(a)):
                q=F(1,len(self.options(a)))
                out.append((w,a,a,index,pa*self.rho*q))
                out.append((w,None,a,index,pa*self.theta*self.rows[a][EOS]*q))
            for b in self.alphabet:
                unit=a+b
                for index,w in enumerate(self.options(unit)):
                    out.append((w,b,unit,index,pa*self.theta*self.rows[a][b]/len(self.options(unit))))
        return out

    def probability(self, observed):
        return self.analyze(observed)['evidence']

    def analyze(self, observed):
        if not isinstance(observed,str): raise ValueError('string observation required')
        n=len(observed)
        if not n:
            z=self.rows[BOS][EOS]
            return dict(evidence=z,positive_labelled_paths=1,length_mass={0:z},length_posterior={0:F(1)},viterbi_mass=z,viterbi_text='',viterbi_path=())
        # Every emission consumes >=1 observed codepoint. Canonical length <=2n.
        states=[{} for _ in range(n)]
        states[0][(BOS,0)]=(F(1),1,F(1),'',())
        length_mass=defaultdict(F); count=0; best=None
        def merge(old, mass, paths, vmax, text, path):
            if old is None: return (mass,paths,vmax,text,path)
            om,oc,ov,ot,op=old
            if vmax>ov or (vmax==ov and (text,path)<(ot,op)): ov,ot,op=vmax,text,path
            return (om+mass,oc+paths,ov,ot,op)
        for i,layer in enumerate(states):
            for (ctx,length),(mass,paths,vmax,text,path) in layer.items():
                for unit in self.units:
                    factor=self.rows[ctx][unit[0]]
                    if len(unit)==2: factor*=self.theta*self.rows[unit[0]][unit[1]]
                    for index,w in enumerate(self.options(unit)):
                        if not observed.startswith(w,i): continue
                        j=i+len(w)
                        if j>n: continue
                        f=factor/len(self.options(unit))
                        if j==n: f*=self.rows[unit[-1]][EOS]
                        elif len(unit)==1: f*=self.rho
                        if not f: continue
                        newlen=length+len(unit); nm=mass*f; nv=vmax*f
                        nt=text+unit; np=path+((unit,index,w),)
                        if j==n:
                            length_mass[newlen]+=nm; count+=paths
                            if best is None or nv>best[0] or (nv==best[0] and (nt,np)<(best[1],best[2])): best=(nv,nt,np)
                        else:
                            k=(unit[-1],newlen)
                            states[j][k]=merge(states[j].get(k),nm,paths,nv,nt,np)
        z=sum(length_mass.values(),F())
        return dict(evidence=z,positive_labelled_paths=count,length_mass=dict(sorted(length_mass.items())),length_posterior={l:p/z for l,p in sorted(length_mass.items())} if z else {},viterbi_mass=best[0] if best else F(),viterbi_text=best[1] if best else None,viterbi_path=best[2] if best else None)

    def joint_text_probability(self, observed, text):
        """P(observation, entire canonical text), summing its labelled partitions."""
        if any(c not in self.alphabet for c in text): return F()
        source=F(1); ctx=BOS
        for c in text: source*=self.rows[ctx][c];ctx=c
        source*=self.rows[ctx][EOS]
        states={(0,0):F(1)}
        for i in range(len(text)):
            for j in range(len(observed)+1):
                mass=states.get((i,j),F())
                if not mass: continue
                for size in (1,2):
                    unit=text[i:i+size]
                    if len(unit)!=size: continue
                    factor=self.theta if size==2 else (F(1) if i+size==len(text) else self.rho)
                    for w in self.options(unit):
                        if observed.startswith(w,j):
                            k=(i+size,j+len(w))
                            states[k]=states.get(k,F())+mass*factor/len(self.options(unit))
        return source*states.get((len(text),len(observed)),F())

    def stopped_frontier(self, steps):
        if not isinstance(steps,int) or steps<0: raise ValueError('nonnegative integer steps required')
        active={BOS:F(1)}; stopped=F(); rows=[]
        for step in range(1,steps+1):
            nxt=defaultdict(F)
            for ctx,mass in active.items():
                for w,dest,unit,index,p in self.kernel(ctx):
                    if dest is None: stopped+=mass*p
                    else: nxt[dest]+=mass*p
            active=dict(nxt)
            rows.append(dict(step=step,stopped=stopped,surviving=sum(active.values(),F()),combined=stopped+sum(active.values(),F())))
        return rows


def posterior(models, observed):
    """Uniform prior on each declared (model label, key) entry, including duplicates."""
    entries=[]
    for label,key,m in models:
        entries.append(dict(label=label,key=tuple(key),analysis=m.analyze(observed)))
    total=sum((r['analysis']['evidence'] for r in entries),F())
    for r in entries:r['posterior']=r['analysis']['evidence']/total if total else None
    return dict(marginal_evidence=total/len(entries) if entries else F(),entries=entries,supported=bool(total))
