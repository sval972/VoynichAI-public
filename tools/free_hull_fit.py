"""One exposed fitting-only measurement. Never load a paired answer or whole offer."""
import hashlib
import json
from pathlib import Path
import re
import sys
from collections import Counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
OUT = ROOT/'results/preparation/phase1/free_hull_fit'
SIZES = (149,315,502,1154)
SEAL = 'results/preparation/phase1/anonymous_retrieval/seal.json'
PINS = {
    SEAL: '54bbc05422c5292e89dc7af846f54965a019c80ba9686a89ed6f237e21fe9fd9',
    'tools/h003_retrieve.py':'222cb698bb0bbdfa1f4fa7c215d5eee0a93c5746e78aa2a0cae2db0ff82615aa',
    'tools/h003_fit_frames.py':'aea34ab5c1f508a443371e134aa2098665ce87192beb2fdf868f7e95a7c29932',
    'tools/abbr_direction_custody.py':'b314800df151dc139af1f797df394a75f07b12d876108256d2878e077e864675',
    'tools/free_hull_limits.py':'1a7498f81df0185758e8db0a7bb6bd6aadf6dbd6f4a7303eccb7e4be59b65d95',
    'tools/free_hull_verify.py':'303da347cdc021a07f0527a383a526bf4c9f2f518c17504dc2b7810cf0bd9278',
    'tools/free_hull_invented.py':'38978246d12c033ea1c57ec62aad91566ca47e74c54a13ec27bc98ba3cc45a65',
}


def need(ok):
    if not ok:
        raise ValueError('check')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pinned(path, h):
    p = ROOT/path
    need(p.resolve(strict=True)==p)
    raw = p.read_bytes()
    need(digest(raw)==h)
    return raw


# Both original writers used JSON strings with ensure_ascii=True. Use only
# opaque key equality by digest of matching byte spans. Never decode names.
QUOTED = rb'"(?:[^"\\]|\\.)*"'
def label(raw, m):
    return hashlib.sha256(memoryview(raw)[m.start(1):m.end(1)]).digest()


def allowlist(key, receipt, name, group_count, offer_hashes):
    tag = b'"'+name.encode('ascii')+b'"'
    start = receipt.index(tag+b': {')
    lo = receipt.index(b'"fit_groups": [', start)+len(b'"fit_groups": [')
    hi = receipt.index(b'\n  ]',lo)
    labels = [label(receipt,m) for m in re.compile(b'('+QUOTED+b')').finditer(receipt,lo,hi)]
    need(len(set(labels))==len(labels)==group_count)
    index = {v:i for i,v in enumerate(labels)}
    head = rb'"([a-f0-9]{24})":\{"collection":'+tag+rb',"kind":"true","expanded_side":([01]),"groups":\{'
    m, = re.finditer(head,key)
    ident = m[1].decode('ascii')
    side = 1-int(m[2])
    end = key.index(b'},"sha256":"',m.end())
    need(key.startswith(b'},"sha256":"'+offer_hashes[ident].encode()+b'"}',end))
    allow = {}
    for token in re.compile(b'('+QUOTED+rb'):"([0-9a-f]{20})"').finditer(key,m.end(),end):
        opaque = label(key,token)
        if opaque in index:
            allow[token[2]]=index[opaque]
    need(len(allow)==group_count and set(allow.values())==set(range(group_count)))
    # Only fitting token totals from the existing metadata, never the document roster.
    pos = key.index(tag+b':{"source_sha256":',key.index(b'"support":{'))
    lo = key.index(b'"family_tokens":{',pos)+len(b'"family_tokens":{')
    hi = key.index(b'},"runs":',lo)
    freq = [None]*group_count
    for token in re.compile(b'('+QUOTED+rb'):([0-9]+)').finditer(key,lo,hi):
        opaque=label(key,token)
        if opaque in index:
            freq[index[opaque]]=int(token[2])
    need(all(freq))
    return (name,ident,dict(sha256=offer_hashes[ident]),allow,freq),side


def plans():
    import h003_fit_frames as frames
    import h003_retrieve as reader
    seal = json.loads(pinned(SEAL,PINS[SEAL]))
    meta = [pinned(path,h) for path,h in frames.PINS.items()]
    commit = json.loads(meta[0])
    need(commit['key_sha256']==digest(meta[1]) and len(commit['offers'])==6)
    need(commit['preparer_sha256']==PINS['tools/abbr_direction_custody.py'])
    for name,(ng,nr,nw) in frames.EXPECTED.items():
        args,side = allowlist(meta[1],meta[3],name,ng,commit['offers'])
        expected = seal['collections'][name]
        need(expected['runs']==nr and expected['words']==nw==sum(args[-1]))
        yield args,side,expected


def prefix(runs,size):
    take=[]
    for _,words in runs:
        take.append(tuple(words[:size]))
        size -= len(take[-1])
        if not size:
            return take
    raise ValueError('short')


def solve(words):
    from free_hull_invented import certificate
    from free_hull_verify import verify
    need(max(map(len,words))<=2048 and sum(len(w)**2 for w in words)<=2_000_000)
    p=certificate(words)
    verify(words,p)
    return p


def measure(groups,joined):
    letters = {x for group in groups for w in group for x in w}
    samples = groups if joined else [(w,) for group in groups for w in group]
    words = [tuple(x for w in group for x in w) for group in samples]
    proof=solve(words)
    basis = proof['basis']
    lengths=Counter(map(len,basis))
    inner=seams=found=edge=used_compound=0
    for group,path in zip(samples,proof['paths'],strict=True):
        cuts=set()
        at=0
        for t in path:
            used_compound+=int(len(t)>1)
            at+=len(t)
            cuts.add(at)
        cuts.remove(at)
        actual=set()
        i=0
        for w in group:
            i+=len(w)
            actual.add(i)
            inner+=len(w)-1
        actual.remove(i)
        need(at==i)
        seams+=len(actual)
        found+=len(cuts-actual)
        edge+=len(cuts&actual)
    need(found<=inner and edge<=seams and
         (lengths[1]==len(letters))==(inner+seams==found+edge))
    # One suffix-free nonprefix plant, independent of the inference code.
    # 0 is outside the pinned source registry. The first handle maps to 0.
    first=words[0][0]
    need(0 not in letters and len(letters)>=2)
    def plant(w):
        return tuple(a for x in w for a in ((0,) if x==first else (0,x)))
    coded=solve([plant(w) for w in words])
    need(coded['basis']==sorted(map(plant,basis)))
    need(coded['paths']==[tuple(map(plant,row)) for row in proof['paths']])
    need(inner+seams+len(words)==sum(map(len,words)))
    return dict(units=len(words),alphabet=len(letters),recovered=lengths[1],
                all_types=lengths[1]==len(letters),basis_by_length=sorted(lengths.items()),
                compound_uses=used_compound,internal=[found,inner],seams=[edge,seams],
                planted_verified=True)


def measure_both(groups):
    plain=measure(groups,False)
    joined=measure(groups,True)
    need(plain['internal'][1]==joined['internal'][1])
    need(plain['internal'][0]>=joined['internal'][0] and plain['recovered']>=joined['recovered'])
    return [plain,joined]


def run():
    need(__debug__ and sys.flags.isolated and sys.dont_write_bytecode)
    need(Path.cwd()==ROOT and OUT.resolve()==OUT and not OUT.exists())
    for k,v in PINS.items():
        pinned(k,v)
    import free_hull_limits as guard
    import h003_retrieve as reader
    stop=guard.start()
    OUT.mkdir(exist_ok=False)
    (OUT/'started').open('xb').close()
    plan=list(plans())
    need(len(plan)==2)
    report={}
    for args,side,expected in plan:
        runs=reader.project(args,side)
        need(all(expected[k]==v for k,v in reader.describe(runs).items()))
        report[args[0]]={n:measure_both(prefix(runs,n)) for n in SIZES}
        guard.check()
    for k,v in PINS.items():
        pinned(k,v)
    need(plan==list(plans()))
    report['resources']=guard.check()
    data=reader.pack(report)
    need(len(data)<65536)
    target=OUT/'summary.json'
    with target.open('xb') as f:
        f.write(data)
    need(target.read_bytes()==data)
    print('complete',digest(data),guard.check())
    stop.set()


if __name__=='__main__':
    try:
        need(sys.argv[1:]==['practice'])
        run()
    except BaseException:
        sys.exit('Hold. Preserve. No retry.')
