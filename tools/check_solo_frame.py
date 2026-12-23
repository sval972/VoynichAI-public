import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from solo_frame import *
def toy():
    def line(j,t,p,h,i):
        return cov.Line('toy',p,p[:-1],'train',h,i,'h','s','v',j,p+'.'+str(j),'P0','strict',('abc',*t,'axc'))
    def single(j,t):return line(j,t,'f1r','q1-1',0)
    return [single(1,['abc',None]),single(2,[None,'axc']),single(3,['abc','abc']),
            single(4,['abc','abc','axc']),line(5,['axc','abc','def'],'f2r','q1-2',1)]
def check():
    t=toy()
    B,E,A,L=blind(t)
    assert len(B)==2 and len(E)==1 and len(summarize(B,E)[0])==1
    audit(t,B,E)
    def swap(r):
        return replace(r,slots=tuple({'abc':'axc','axc':'abc'}.get(w,w) for w in r.slots))
    assert blind([swap(r) for r in t[::-1]])==blind(t)
    assert not sources(B,replace(E[0],fold=0))
    assert not sources([replace(B[0],labels=('abc','abc')),B[1]],E[0])
    for x in (t+[t[0]],t+[replace(t[0],loc='f1r.6',fold=4)],t+[replace(t[1],loc='f1r.8',sheet='different')]):
        try:blind(x)
        except AssertionError:continue
        raise AssertionError
    assert match([(E,A),(E,A)])['exact']==1
    print('blind admission, exclusions, swaps, address and sheet checks passed')
if __name__=='__main__':check()
