"""X. Only invented literal IVTFF records and analytical controls."""
import sys,hashlib
from pathlib import Path
from fractions import Fraction
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'src')]
from corpus.ivtff import parse_ivtff
from repeat_admit import quality,par
from move_chain import bounds,binary
from move_coincidence import key,lawdp,tail
def parse(body,w='IT',kind='P0',extra=''):
    abc={'IT':'EvaT','ZL':'Eva-'}[w]
    # Invented f0000r. Parser test only, no database or real sheet lookup.
    t=f'#=IVTFF {abc} 2.0\n<f0000r>\n<f0000r.1,@{kind}>'+body+extra
    R,_=parse_ivtff(t,w,hashlib.sha256(t.encode()).hexdigest())
    for i,r in enumerate(R):r['_serial']=i
    x=par.project([(R[0],'fake',None)])[0][0]
    return R[0],quality(R[0],x),R
def bits(r):
    # Read separators between successive invented letters only.
    letters='';bits=[];prior='0'
    for c in r['text_without_comments']:
        if c in '.,':prior='1' if c=='.' else '?'
        else:
            if letters:bits.append(prior)
            letters+=c;prior='0'
    return letters,''.join(bits)
def tests():
    for w in ('IT','ZL'):
        a,z,_=parse('<%>ab.cd.ef.gh<$>',w)
        assert a['paragraph_start'] and a['paragraph_end'] and z=='strict'
        b,v,_=parse('ab,c.d.ef.gh',w)
        assert v=='spacing'
        s,P=bits(a);t,Q=bits(b);assert s==t
        lo,hi,_,n=bounds(P,Q)
        assert n==2 and (lo[1],hi[1])==(0,1)
        c,_,_=parse('ab. c d.ef.gh',w)
        assert bits(c)==bits(a)
        c,_,_=parse('ab.cdx.ef.gh',w)
        assert bits(c)[0]!=s
        c,z,_=parse('ab.c[d:e].ef.gh',w)
        assert c['alternatives'] and z!='strict'
        c,_,_=parse('ab.c[d:e.f].ef.gh',w)
        assert len(c['segments'])==4
        for text in ('ab.c?.ef.gh','ab.c!d.ef.gh','ab.c%d.ef.gh','ab.c{d}.ef.gh','ab.c@156;.ef.gh',
                     'ab<->cd.ef.gh','ab<~>cd.ef.gh','ab.cd.ef.gh<!inserted>'):
            assert parse(text,w)[1] not in ('strict','spacing')
        c,z,R=parse('ab.cd./\n/ef.gh',w,extra='\n<f0000r.3,+P0>ab.cd.ef.gh')
        assert bits(c)==bits(a) and len(R)==2 and c['source_line_end']==c['source_line_start']+1
        assert [x['locus_number'] for x in R]==[1,3]
        _,z,_=parse('ab.cd.ef.gh',w,extra='\n<f0000r.2,=P0>ab.cd.ef.gh')
        assert z=='interruption'
    # An apparent shift caused by a shared latent landmark with exclusive opposite judgments.
    for fine,p in [(False,6),(True,3)]:
        t='....AB......'
        d=lawdp(key(t,fine));a,b=tail([d]*3,3)['tail']
        assert Fraction(a,b)==Fraction(1,p**3)
    # Deleting an interior common cut and collapsing its index creates adjacency.
    assert binary('AXB')[0][1]==0 and binary('AB')[0][1]==1
    assert lawdp(key('AXB',False))=={0:2} and lawdp(key('AB',False))=={1:2}
if __name__=='__main__':
    assert __debug__
    tests();print('ok')
