"""After unblinding. Recount frozen contrasts and diagnose zero opportunities."""
from collections import defaultdict,Counter
from pathlib import Path
from unicodedata import normalize
import sys,re
sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_irish_discovery as a
from irish_prefix_discovery import read,TRAIN,DIGEST,sha256


def main():
    raw=TRAIN.read_bytes()
    assert sha256(raw).hexdigest()==DIGEST
    data,text=a.parse(raw)
    saved,proofs,trans=map(read,['donors','evidence','transfer'])
    assert not set(text['A'].values())&set(text['N'].values())
    for p in 'NA':
        d='N' if p=='A' else 'A'
        hist=Counter(text[p].values())
        assert saved['coverage'][p]==dict(sentences=len(text[p]),distinct=len(hist),
                repeated=sum(n>1 for n in hist.values()),duplicate_occurrences=sum(n for n in hist.values() if n>1),
                duplicate_pairs=sum(n*(n-1)//2 for n in hist.values()),cross=0,slots=len(data[p]))
        vocab=defaultdict(set)
        marks={}
        for block in raw.decode().strip().split('\n\n'):
            first,_,*lines=block.splitlines()
            i=int(first.split()[-1])
            if i not in text[p]:
                continue
            for line in lines:
                f=line.split('\t')
                if not re.fullmatch(r'(?:_|SpaceAfter=No|NamedEntity=[^|]+)(?:\|(?:SpaceAfter=No|NamedEntity=[^|]+))*',f[9]):
                    continue
                w,l=[normalize('NFC',x.lower()) for x in f[1:3]]
                if not w.isalpha():
                    continue
                if l!='_':
                    vocab[w].add(l)
                hp=bool(re.search(r'(?:^|\|)Form=(?:[^|,]+,)*HPref(?:,|\||$)',f[5]))
                marks[i,int(f[0])]=(w,l,hp)
        for opening in ('open','vowel'):
            train,test=[a.entries(data[k],'h',opening=='vowel') for k in (d,p)]
            for mode in ('unique','all'):
                key='/'.join([d,'h',opening,mode,'set'])
                eligible=a.prune(test,mode=='unique')
                summary=proofs[key]
                for idx in (2,3):
                    known={x[idx] for x in train}
                    subsets=[x for x in eligible if x[idx] not in known]
                    statuses=defaultdict(set)
                    for row in subsets:
                        statuses[row[4]].add(row[5])
                    print(key,('literal' if idx==2 else 'stripped'),len(subsets),
                          'both marks',sum(len(x)==2 for x in statuses.values()))
                calls=set(trans[key]['cue'])
                records=[]
                for i,j,left,_,b,h in eligible:
                    w,l,hp=marks[i,j]
                    assert (w=='h'+b)==bool(h)
                    if h:
                        c='other'
                        if w==l:
                            c='lexical'
                        if w[1:]==l and l in vocab[l]:
                            c='positive'
                        records.append((b,c,left[-1] in calls,hp,(len(vocab[w])>1)+2*(len(vocab[b])>1)))
                for title in ('full','unambiguous'):
                    v=[t for t in records if not t[-1] or title=='full']
                    cls=defaultdict(set)
                    for b,k,*_ in v:
                        cls[b].add(k)
                    for suffix in ('','_shared'):
                        z=[t for t in v if not suffix or {'lexical','positive'}<=cls[t[0]]]
                        report=summary[title+suffix]
                        assert report['total']==len(z) and report['bases']==len({t[0] for t in z})
                        for label in ('positive','lexical','other'):
                            u=[t for t in z if t[1]==label]
                            assert report['classes'][label]==[sum(t[2]==j for t in u) for j in range(2)]
                            assert report['hpref'][label]==[sum(t[2]==j and t[3] for t in u) for j in range(2)]
                            assert report['ambiguous'][label]==[sum(t[-1]==j for t in u) for j in range(4)]
    print('verified exposure, marked opportunities, multiple lemmas, HPref and shared bases')


if __name__=='__main__':
    assert __debug__
    main()
