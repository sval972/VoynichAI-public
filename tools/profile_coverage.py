"""E2448 internal aggregate check. No project imports or panel records."""
import hashlib
import json
import subprocess
from collections import Counter
from math import comb
from pathlib import Path
from fractions import Fraction as F

ROOT = Path(__file__).resolve().parents[1]
PINS = {
    'admission': '6b5235576d2495534bb8baa8e6c37bbec6d4b61c24d293d85a8401c820732596',
    'all': '5fe7ffdc96a84c5f245ffa35f5c51404ffc734192276b2c12f6b1571ad9b0b35',
    'train': 'e8379ccdac1d640584cf26d565438c66a02d46a79eb8faee913e0d6f711650c9',
    'validation': 'a64790023b2b28677af938170f018bac1ce450964a71c76d07c853f7c3ad97b3'
}
SOURCE = '7abbd0aad13c98660b720e5762f703b65a417e7b'
LEVELS = ('sheet', 'gathering')
SCOPES = ('all','train','validation')


def require(cond, msg):
    if not cond:
        raise ValueError(msg)


def pinned():
    raw = {}
    for name, pin in PINS.items():
        rel = 'reports/attribution/'+name+'.json'
        path = ROOT / rel
        require(path.resolve(strict=True) == path and path.is_file(), 'scope')
        reference = subprocess.check_output(
            ['git','cat-file','blob',SOURCE+':'+rel], cwd=ROOT)
        require(hashlib.sha256(reference).hexdigest() == pin, 'source digest')
        require(path.read_bytes() == reference, 'working bytes')
        raw[name] = reference
    return raw


def project(data):
    def state(x):
        counts = Counter(x['counts'])
        require(all(type(n) is int and n>0 for n in counts.values()), 'bad count')
        return counts, tuple(x['units'])
    return state(data['initial']), {
        level: {k: state(v) for k,v in data['deletions'][level].items()}
        for level in LEVELS}


def contributions(view):
    ((total, dims), deletions) = view
    out = {}
    for i, level in enumerate(LEVELS):
        block = deletions[level]
        require(len(block) == dims[i], 'missing deletion')
        parts = {}
        for k, (retained, units) in block.items():
            require(units[i] == dims[i]-1, 'wrong unit loss')
            require(retained < total, 'nonpartition')
            parts[k] = total-retained
        require(sum(parts.values(), Counter()) == total, 'profile totals')
        # Recompute the contribution histogram from scalar complements.
        require(Counter(c.total() for c in parts.values()) ==
                Counter(total.total()-v.total() for v,_ in block.values()), 'sizes')
        out[level] = parts
    sheets, gatherings = (out[k] for k in LEVELS)
    # Existing catalogue key hierarchy only, never interpret a membership physically.
    parent = {s:s.partition('-')[0] for s in sheets}
    require(set(parent.values()) == gatherings.keys(), 'parents')
    for g, bucket in gatherings.items():
        selection = [v for s,v in sheets.items() if parent[s] == g]
        require(sum(selection, Counter()) == bucket, 'nested counts')
        require(deletions['gathering'][g][1][0] == dims[0]-len(selection), 'sheet totals')
    for s, (_, units) in deletions['sheet'].items():
        require(units[1] == len({parent[t] for t in sheets if t!=s}), 'gathering totals')
    return out


def summarise(vectors):
    vectors = [c for c in vectors if c.total()]
    sizes = Counter(c.total() for c in vectors)
    repeated = [c for c in vectors if c.total()>=2]
    result = dict(size_histogram=dict(sorted(sizes.items())), units=len(vectors),
                  panels=sum(c.total() for c in vectors),
                  repeated_units=len(repeated), repeated_panels=sum(c.total() for c in repeated),
                  panel_pairs=sum(comb(c.total(),2) for c in repeated))
    for field, pos in [('hand',0),('variety',1),('illustration',2),('profile',slice(None))]:
        n_mixed = pairs = mass = 0
        rate = F()
        for c in repeated:
            labels = Counter()
            for profile,n in c.items():
                if n:
                    labels[profile[pos]] += n
            n_mixed += len(labels)>1
            diff = comb(c.total(),2)-sum(comb(n,2) for n in labels.values())
            mass += c.total() if diff else 0
            pairs += diff
            rate += F(diff,comb(c.total(),2))
        result[field] = dict(multi_label_units=n_mixed, unlike_pairs=pairs, mixed_panels=mass,
                             mean=str(rate/len(repeated)) if repeated else None)
    return result


def check_partition(a,t,v):
    require(t.keys()|v.keys()==a.keys(), 'split scope')
    require(all(a[k]==t.get(k,Counter())+v.get(k,Counter()) for k in a), 'split margins')
    require(all(c.total()>0 for block in (t,v) for c in block.values()), 'empty represented unit')


def hist(pairs):
    return [list(point)+[count] for point,count in sorted(Counter(pairs).items())]


def sizes(block):
    return Counter(k.partition('-')[0] for k in block['sheet'])


def losses(block, total):
    # Unit incidences that exhaust a category vs incidences leaving another carrier.
    result={}
    for name,idx in zip(('H','L','I','profile'),(0,1,2,slice(None))):
        counts=Counter()
        for c in block.values():
            counts.update({p[idx] for p in c})
        require(set(counts)=={p[idx] for p in total},'level mismatch')
        result[name] = [len(counts),counts.total(),sum(x==1 for x in counts.values())]
    return result


def audit(raw):
    adm = json.loads(raw['admission'])
    require(adm['loss']=={'hand':8,'stratum':23}, 'eligibility loss')
    views = {scope:project(json.loads(raw[scope])) for scope in SCOPES}
    blocks = {s:contributions(v) for s,v in views.items()}
    result = {}
    for scope, ((total,dims),_) in views.items():
        keys = adm['units'][scope]
        n,groups,ns,ng,nc = keys['units']
        require(keys['units']=={'all':[138,67,43,13,10],'train':[87,41,34,13,9],
                                'validation':[51,26,24,12,4]}[scope],'published totals')
        required={'1AH','1AP','1AT','2BB','2BH','2BT','3AS','3BH','3BS','5BH'}
        if scope=='train':
            required.remove('5BH')
        if scope=='validation':
            required={'1AH','2BB','3BS','5BH'}
        require(set(total)==required,'occupied cells')
        require((n,ns,ng,nc)==(total.total(),*dims,len(total)), 'admission mismatch')
        block = blocks[scope]
        require(Counter(p for c in block['sheet'].values() for p in c)==keys['sheets_by_profile'],
                'sheet profile memberships')
        result[scope] = dict(groups=groups, profiles=dict(total),
                             sheet_memberships=keys['sheets_by_profile'],
                             loss={l:losses(block[l],total) for l in LEVELS},
                             sheets_per_gathering=dict(Counter(sizes(block).values())),
                             **{l:summarise(block[l].values()) for l in LEVELS})
        require(result[scope]['loss']['sheet']['profile'][1]==sum(keys['sheets_by_profile'].values()),
                'incidences')
    require(Counter(','.join(sorted(c)) for c in blocks['all']['sheet'].values() if len(c)>1)
            == adm['shared_profiles'], 'mixed profiles')
    require(sum(result[s]['groups'] for s in SCOPES[1:])==result['all']['groups'], 'split groups')
    result['overlap'] = {}
    for l in LEVELS:
        a,t,v = (blocks[s][l] for s in SCOPES)
        both = t.keys() & v.keys()
        check_partition(a,t,v)
        if l=='sheet':
            require(len(both)==adm['shared_split'], 'shared sheets')
        result['overlap'][l] = dict(shared=len(both), train_only=len(t)-len(both),
              validation_only=len(v)-len(both), train_panels=sum(t[k].total() for k in both),
              validation_panels=sum(v[k].total() for k in both),
              joint=hist((t.get(k,Counter()).total(),v.get(k,Counter()).total()) for k in a))
    a,t,v=(sizes(blocks[s]) for s in SCOPES)
    result['overlap']['gathering']['by_sheets']=hist((t[k],v[k],a[k]) for k in a)
    result['loss']=adm['loss']
    return result


if __name__=='__main__':
    print(json.dumps(audit(pinned()), sort_keys=True, indent=2))
