"""Independently cross-tabulate Ecl and HPref on the fixed TRAIN rosters."""
from collections import defaultdict,Counter
from pathlib import Path
from hashlib import sha256
from unicodedata import normalize
import sys,re
sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_irish_discovery as alt
import irish_withholding as w


def main():
    raw=w.m.TRAIN.read_bytes()
    assert sha256(raw).hexdigest()==w.m.DIGEST
    data,_=alt.parse(raw)
    nominations=w.read('classes')
    evidence=w.read('evidence')
    vocab=defaultdict(set)
    annotations={}
    for s in raw.decode().strip().split('\n\n'):
        fid,_,*lines=s.splitlines()
        i=int(fid.split()[-1])
        r='N' if i<2925 else 'A'
        for line in lines:
            f=line.split('\t')
            if not re.fullmatch(r'(?:_|SpaceAfter=No|NamedEntity=[^|]+)(?:\|(?:SpaceAfter=No|NamedEntity=[^|]+))*',f[9]):
                continue
            x,l=[normalize('NFC',x.lower()) for x in f[1:3]]
            if x.isalpha():
                if l!='_':
                    vocab[r,x].add(l)
                annotations[i,int(f[0])]=x,l,f[5]
    for d,r in ('NA','AN'):
        for c,tag in [('g','Ecl'),('h','HPref')]:
            k=d+c
            admission=nominations[k]['selected']
            expected='c' if c=='g' else 'aeiouáéíóú'
            units=[]
            for i,j,_,_,base,z in alt.prune(alt.entries(data[r],c),True):
                if not z:
                    continue
                x,l,feat=annotations[i,j]
                assert x==c+base
                flag=bool(re.search(r'(?:^|\|)Form=(?:[^|,]+,)*'+tag+r'(?:,|\||$)',feat))
                lab='other'
                if x==l:
                    lab='lexical'
                elif x[1:]==l:
                    lab='attested' if l in vocab[r,l] else 'bare_missing'
                amb=max(len(vocab[r,base]),len(vocab[r,x]))>1
                units.append((base[0] in admission,base[0] in expected,flag,lab,amb))
            for key,summary in evidence[k].items():
                if key in ('active_disagreement','expected_opening','fixed_vowel_ending'):
                    continue
                subset=[(f,l,a) for on,ex,f,l,a in units if
                        set(key.split('/'))<={'all','on' if on else 'off','expected' if ex else 'outside'}]
                assert len(subset)==summary['marks']
                assert sum(v[0] for v in subset)==summary['flag']
                assert sum(v[2] for v in subset)==summary['ambiguous']
                for lab in ['attested','bare_missing','lexical','other']:
                    flags=[f for f,l,a in subset if l==lab]
                    assert len(flags)==summary.get(lab,0) and sum(flags)==summary.get(lab+'_flag',0)
            print('checked receiver contrasts',k,len(units))


if __name__=='__main__':
    assert __debug__
    main()
