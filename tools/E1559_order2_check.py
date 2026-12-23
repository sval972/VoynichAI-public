"""Additional owned verification; never reads corpus or result payloads."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import hashlib,json,time
from tools import E1559_core as core

START,EOS=core.science.old.prior.START,core.science.old.prior.EOS


class Model:
    alphabet=['a','q','y']
    def __init__(self,z):
        self.z=z;self.initial=dict(zip(self.alphabet,([F(1,2),F(1,3),F(1,6)] if z==0 else [F(1,5),F(3,10),F(1,2)]),strict=True))
    def row(self,context):
        a=-1 if context[0]==START else self.alphabet.index(context[0]);b=self.alphabet.index(context[1]);raw=[1+(2*a+3*b+5*j+a*b+j*b+self.z*(j+2))%9 for j in range(4)];n=sum(raw);return dict(zip((*self.alphabet,EOS),(F(x,n) for x in raw),strict=True))


def reference(m,w):
    p=m.initial[w[0]]
    for j in range(1,len(w)):
        context=(START,w[0]) if j==1 else (w[j-2],w[j-1]);p*=m.row(context)[w[j]]
    p*=m.row((START,w[0]) if len(w)==1 else tuple(w[-2:]))[EOS]
    return p


def run():
    models={z:Model(i) for i,z in enumerate(('A','B'))};classes=dict(A=Counter({'aa':3,'qay':2,'qqq':1}),B=Counter({'ay':2,'qq':4,'yyy':2}));pi=F(2,7);g0=F(3,8)
    assert all(m.row(('a','q'))!=m.row(('y','q')) for m in models.values())
    profiles=[core.six.Profiles(models,pi,classes,float(g0),a,lambda:None) for a in (False,True)];scaffolds=[core.Scaffold(p,6,a,lambda:None) for p,a in zip(profiles,(False,True),strict=True)];checks=0;started=time.monotonic()
    for L in range(1,7):
        exact=defaultdict(lambda:[F() for _ in core.LABELS])
        for cs in product(models['A'].alphabet,repeat=L):
            assert time.monotonic()-started<30;w=''.join(cs);a,b=(reference(models[z],w) for z in ('A','B'));Q=pi*a+(1-pi)*b;r=F(2*classes['A'][w]+1,2*classes['B'][w]+1);gate=r*g0/(1-g0+r*g0);values=(a,b,Q*gate,Q*(1-gate),(a+F(classes['A'][w],sum(classes['A'].values())))/2,(b+F(classes['B'][w],sum(classes['B'].values())))/2)
            for i,x in enumerate(values):exact[core.flag(w)][i]+=x
        for flag,values in exact.items():
            for s in scaffolds:
                den=s.denominators(flag)
                for z,x in zip(core.LABELS,values,strict=True):
                    lo,hi=den[z];assert F.from_float(float(lo))<=x<=F.from_float(float(hi)),(flag,z,x,lo,hi);checks+=1
    words=['aaa','aya','aaa','qaq','qyq','qaq'];a,b=[core.tail(words,s,a,lambda:None) for s,a in zip(scaffolds,(False,True),strict=True)];delta=core.science.compare(a,b);assert a['observed_repeat_events']==2
    return dict(status='PASS',source_payload_reads=0,after_original_freeze=True,nondegenerate_order2_rows=True,distinct_classes_prior_and_gate=True,exact_scaffold_enclosures=checks,all_strings_through_length6=True,maximum_seen_mass_delta=delta,seconds=time.monotonic()-started)


if __name__=='__main__':
    out=Path('results/E1559/order2_additional');out.mkdir(exist_ok=False)
    def write(name,obj):
        with (out/name).open('x',encoding='utf8') as f:json.dump(obj,f,indent=2);f.write('\n')
    write('started.json',dict(source_payload_reads=0,code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),core_sha256=hashlib.sha256(Path('tools/E1559_core.py').read_bytes()).hexdigest()))
    try:r=run();write('complete.json',r);print(json.dumps(r))
    except BaseException as e:write('original_failure.json',dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0));raise
