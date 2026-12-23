"""E2412 authorized external TRAIN feasibility only. No fitting or scoring."""
from pathlib import Path
import hashlib,sys
from itertools import islice
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sheet_pair_layouts import ROOT,layout,overlay,sections,need
need(hashlib.sha256((ROOT/'tools/scale_train_once.py').read_bytes()).hexdigest()=='5524c30d03a383154f78a64b4f25b9d47c926fbdc379472e8b8d73f0e97c6cd5')
from scale_train_once import SOURCES,tokens


def projected(language):
    folder,n,digest=SOURCES[language]
    p=ROOT/'results'/'preparation'/folder/'train2'/'body.bin'
    need(p.resolve()==p)
    body=p.read_bytes()
    need(len(body)==n and hashlib.sha256(body).hexdigest()==digest)
    module=ROOT/'src/statistics/lemma_control.py'
    need(hashlib.sha256(module.read_bytes()).hexdigest()=='80fe591c693637efc486b4ecc2153b39e2aeeeafcc8bab5fdb294cadea1e6d76')
    sys.path.insert(0,str(module.parent))
    import lemma_control
    need(Path(lemma_control.__file__).resolve()==module)
    # The exposed training view is a reflowed sequence of filtered tokens.
    return list(islice(tokens(lemma_control,body),26176))


def preflight():
    need(set(SOURCES)=={'Latin','Gothic'})
    sec=sections()
    for language in ('Latin','Gothic'):
        words=projected(language)
        need(len(words)==26176 and all(x.isalpha() for x in words))
        sizes=[]
        for w in ('IT','ZL'):
            d=layout(w)
            n=sum(x['slots'] for x,h in d)
            rows=overlay(w,d,words[:n],sec)
            pairs=sum(len(r.pairs('strict')) for r in rows)
            need(pairs=={'IT':19502,'ZL':7640}[w])
            sizes.append((w,n,pairs))
        print(language,sizes,'surface handles required',len(set(''.join(words))))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]!=['preflight']:
        raise SystemExit(2)
    preflight()
