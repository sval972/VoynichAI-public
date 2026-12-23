"""Change the edit graph while preserving typed equality and all role laws."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import fsum
from pathlib import Path
from random import Random
from types import SimpleNamespace
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1991 as reference, E2009 as bound

base,page,encode,ref,markers = reference.base,reference.page,reference.encode,reference.ref,reference.markers
roles=reference.role
SOURCE,VIEWS,Q=reference.SOURCE,reference.VIEWS,reference.Q
OUT='results/E2010'
REG='data/metadata/E2010_registration.json'
PROTOCOL='experiments/E2010_CANONICAL_UNIT_EDIT_CAPACITY_PROTOCOL.md'
CODE='tools/E2010.py'
HARD_SECONDS=600
LABELS=('TYPED','CANONICAL')
MARGIN=1


def remember(words,left,right):
    for word,units in words:
        code=tuple(units)
        assert left.setdefault(word,code)==code, 'inconsistent typed-to-unit mapping'
        assert right.setdefault(code,word)==word, 'noninjective canonical representation'


def graph_from(edges):
    arrays=tuple(tuple(sorted(group)) for group in edges)
    neighbors=[]
    for group in arrays:
        links=defaultdict(list)
        for a,b in group:
            assert a!=b
            links[a].append(b)
            links[b].append(a)
        neighbors.append(links)
    return SimpleNamespace(edges=arrays,neighbors=neighbors)


def graph_pair(words,canonical,alphabet,audit):
    typed=ref.Graph(words,audit)
    opaque={''.join(alphabet[c] for c in canonical[w]):w for w in words}
    assert len(opaque)==len(words) and all(key for key in opaque)
    raw=ref.Graph(set(opaque),audit)
    projected=graph_from(tuple((opaque[a],opaque[b]) for a,b in group) for group in raw.edges)
    relation=lambda graph:{tuple(sorted(pair)) for group in graph.edges for pair in group}
    x,y=(relation(g) for g in (typed,projected))
    splits=x-y,y-x,x&y
    changed=graph_from(splits[:2])
    status=dict(types=len(words),typed_edges=list(map(len,typed.edges)),
                canonical_edges=list(map(len,projected.edges)),membership_edges=list(map(len,splits)))
    return dict(TYPED=typed,CANONICAL=projected,CHANGED=changed),status


def part(target,donors,fit,graphs,audit,budget):
    counts={k:{r:data for r,data in roles.role_counts(target,graph,audit).items() if r[0]!=r[1]}
            for k,graph in graphs.items()}
    width={k:{r:tuple(data[:2]) for r,data in c.items()} for k,c in counts.items()}
    assert all(v==width['TYPED'] for v in width.values())
    n=sum(x[0] for x in width['TYPED'].values())
    details=dict(pair_opportunities=n,familiar=len(target),
                 target_sha=sha256(encode([(r.line,r.index,r.cell[1]) for r in target])).hexdigest())
    if not n:
        return details|dict(forms={},membership=[0,0,0])
    present=sorted({p.cell[1] for p in target})
    q=ref.local_profiles(donors,fit,present,audit)
    packed={r:bound.fitpack.integer_law(p,audit) for r,p in q.items()}
    common={w:min(qr[w] for qr in packed.values()) for w in fit.familiar}
    forms={}
    for label in LABELS:
        graph=graphs[label]
        cells=[]
        for (a,b),(k,*obs) in counts[label].items():
            products=reference.event_masses(packed[a],packed[b],graph,audit)
            cells.append(dict(roles=[a,b],n=k,observed=obs,products=products))
        observed=[sum(c['observed'][i] for c in cells) for i in range(3)]
        iid=[sum(c['n']*c['products'][i] for c in cells) for i in range(3)]
        forms[label]=dict(cross=n,roles=cells,observed=observed,independent=iid)|bound.positive_cap(common,graph,audit)
        budget()
    a,b=[forms[v] for v in LABELS]
    assert a['observed'][0]==b['observed'][0] and a['independent'][0]==b['independent'][0]
    assert (a['common_mass'],a['common_products'][0])==(b['common_mass'],b['common_products'][0])
    for x,y in zip(a['roles'],b['roles'],strict=True):
        assert (x['roles'],x['n'],x['observed'][0],x['products'][0])==(y['roles'],y['n'],y['observed'][0],y['products'][0])
    specials=[sum(row[i] for row in counts['CHANGED'].values()) for i in (2,3)]
    same=sum(a['observed'][1:])-specials[0]
    assert same>=0 and same==sum(b['observed'][1:])-specials[1]
    assert sum(specials)+same+a['observed'][0]<=n
    return details|dict(forms=forms,membership=[*specials,same])


def counts_and_stats(groups,seed,audit,owned,view):
    chosen={g:[r for p in pages.values() for r in p['parts'] if r['pair_opportunities']]
            for g,pages in groups.items()}
    active={g:v for g,v in chosen.items() if v}
    instances={g:sum(sum(r['membership'][:2]) for r in v) for g,v in active.items()}
    membership=[sum(r['membership'][i] for parts in active.values() for r in parts) for i in range(3)]
    support=dict(groups=len(active),pairs=sum(sum(r['pair_opportunities'] for r in v) for v in active.values()),
                 changed_pairs=sum(instances.values()),changed_groups=sum(v>0 for v in instances.values()),
                 membership=membership)
    if not owned:
        assert (support['pairs'],support['groups'])=={'ZL_EVA':(30633,30),'IT_EVA':(220169,42)}[view]
    support['passes']=(support['groups']>=25 and support['pairs']>=5000
                       and support['changed_pairs']>=50 and support['changed_groups']>=15)
    numbers={label:{g:bound.aggregate(v,label) for g,v in active.items()} for label in LABELS}
    expected={'ZL_EVA':3.937,'IT_EVA':10.564}
    if not owned:
        typed=list(numbers['TYPED'].values())
        assert abs(fsum(float(F(row['residual'])) for row in typed)/len(typed)-expected[view])<.0006
        assert all(not F(row['cap']) for row in typed)
    return dict(support=support,numbers=numbers)


def decision(view,seed,audit):
    numbers=view['numbers']
    stats={}
    for i,label in enumerate(LABELS):
        x=numbers[label]
        stats[label]=roles.statistic({g:[F(r['residual'])]*2 for g,r in x.items()},seed+i,audit,MARGIN)
        stats[label]['cap_mean']=fsum(float(F(r['cap'])) for r in x.values())/len(x)
    a,b=(numbers[label] for label in LABELS)
    diff={g:[F(b[g]['residual'])-F(a[g]['residual'])]*2 for g in a}
    rate=roles.statistic(diff,seed+2,audit,MARGIN)
    status=next((label for key,label in (('positive','INCREASE'),('negative','DECREASE'),
                ('equivalent','PRACTICAL_EQUIVALENCE')) if rate[key]),'OPEN')
    return dict(stats=stats,change=rate,paired=status)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    result={}
    for j,view in enumerate(VIEWS):
        canonical,inverse={},{}
        pages=defaultdict(lambda:defaultdict(list))
        for locus,r in sorted(entries[view].items()):
            remember(zip(r['tokens'],r['units'],strict=True),canonical,inverse)
            pages[r['group']][r['page']].extend(ref.half.span(locus,r['tokens']))
        alphabet={u:chr(0xe000+k) for k,u in enumerate(sorted({c for w in canonical.values() for c in w}))}
        known_folds=sorted({folds[g] for g in pages})
        led,fitting={},{}
        for f in known_folds:
            fit=ref.hidden.WidthFit([r for g,b in pages.items() if folds[g]!=f for p in b.values() for r in p])
            graphs,meta=graph_pair(fit.familiar,canonical,alphabet,audit)
            fitting[str(f)]=meta
            checkpoint(dict(view=view,stage='BOTH_GRAPHS',fold=f,**meta))
            for g,b in sorted(pages.items()):
                if folds[g]!=f:
                    continue
                info=led[g]={}
                for p,all_rows in b.items():
                    frame=ref.parity.divide(all_rows,audit)
                    common=[[r for r in side if r.word in fit.familiar] for side in frame] if frame else []
                    info[p]=dict(original_slots=len(all_rows),parts=[
                        part(x,common[1-i],fit,graphs,audit,budget) for i,x in enumerate(common)])
                checkpoint(dict(view=view,stage='BOTH_EDIT_COUNTS',group=g,fold=f,pages=len(b)))
                budget()
        x=counts_and_stats(led,2010000+100*j,audit,owned,view)
        result[view]=x|dict(ledger=led,fits=fitting,types=len(canonical),units=len(alphabet),
                            mapping_sha=sha256(encode(sorted(canonical.items()))).hexdigest())
    all_pages=[p for row in result.values() for g in row['ledger'].values() for p in g.values()]
    if not owned:
        assert len(all_pages)==183 and sum(len(r['parts']) for r in all_pages)==252
    status='UNASSESSABLE'
    if all(r['support']['passes'] for r in result.values()):
        for j,view in enumerate(VIEWS):
            result[view].update(decision(result[view],2010000+100*j,audit))
        a,b=(result[view]['stats']['CANONICAL']['positive'] for view in VIEWS)
        status='ATOMIC_BOTH_EXCLUDED' if a and b else 'ATOMIC_ZL_EXCLUDED' if a else 'ATOMIC_IT_EXCLUDED' if b else 'ATOMIC_OPEN'
    return dict(outcome=status,views=result,source_policy_counts=policy,quanta=Q,protected_access=False)


def codes(word,table):
    picked=[]
    i=0
    while i<len(word):
        fragment=next((z for z in ('ckh','ch','sh') if word.startswith(z,i)),word[i])
        picked.append((i,i+len(fragment),table[fragment]))
        i+=len(fragment)
    return picked


def qualify():
    words={'ckh','sh','ch','ck','ab','aaa','aab','aba','ba'}
    stock='abcdefghijklmnopqrstuvwxyz'
    symbols=list(stock)+['ckh','ch','sh']
    code={s:chr(0xe000+i) for i,s in enumerate(symbols)}
    can={w:tuple(c for _,_,c in codes(w,code)) for w in words}
    inverse={}
    remember(can.items(),{},inverse)
    assert len(inverse)==len(words)
    for audit in (False,True):
        graphs,info=graph_pair(words,can,{c:c for c in code.values()},audit)
        typed_only,atomic_only=map(set,graphs['CHANGED'].edges)
        assert ('ch','ck') in typed_only and ('ckh','sh') in atomic_only
        same={w:tuple(w) for w in words}
        _,q=graph_pair(words,same,{c:c for c in stock},audit)
        assert q['membership_edges'][:2]==[0,0]
        for graph in (graphs[v] for v in LABELS):
            cap=bound.positive_cap({w:100 for w in words},graph,audit)
            assert cap['cap_unit']==max(0,cap['common_products'][0]-sum(cap['common_products'][1:]))
    try:
        remember([('ab',['a']),('b',['a'])],{}, {})
    except AssertionError as error:
        assert 'noninjective' in str(error)
    else:
        raise AssertionError('aliased canonical form accepted')


def fixture():
    _,templates,_,_=markers.edits.fixture(groups=1)
    letters='abcdefghijklmnopqrstuvwxyz'
    table={c:'123456789abcdefghijklmnopqrstuvwxyz'[i] for i,c in enumerate(list(letters)+['ckh','ch','sh'])}
    rolesplit={f'f{700+i}':dict(split='train',pages=[f'f{700+i}r',f'f{700+i}v']) for i in range(45)}
    folds={g:i%5 for i,g in enumerate(rolesplit)}
    stock=[]
    for j in range(2744):
        a,b=divmod(j,196)
        b,c=divmod(b,14)
        stock.append(letters[a]+letters[b]+letters[c]+'ar'*(a%3+1))
    rng=Random(2010001)
    specials=('ch','ck','ckh','sh')
    for proto in (p for p in templates if p['view'].endswith('|strict-v1')):
        is_zl=proto['source']=='ZL'
        for i,(g,spec) in enumerate(rolesplit.items()):
            if i>=43 and is_zl:
                continue
            for p in spec['pages']:
                for n in range(1,9 if is_zl else 19):
                    words=rng.choices(stock,k=7)
                    for j in (0,3,6):
                        words[j]=specials[(i+n//2+j)%4]
                    rendered=[codes(w,table) for w in words]
                    units=[['A'+c for _,_,c in seq] for seq in rendered]
                    spans=[[dict(start=a,end=b,code='A'+c,rule_line=1) for a,b,c in seq] for seq in rendered]
                    yield proto|dict(locus_id=f'{p}.{n}',folio_group=g,fold=folds[g],
                                     tokens=words,units=units,spans=spans),rolesplit,folds


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=HARD_SECONDS:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as stream:
            for row,split,folds in fixture():
                stream.write(encode(row))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert all(v['support']['passes'] for v in result['views'].values())
        assert not result['protected_access']
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['canonical bijection and representation guards', 'added and removed edit edges',
                'scalar codepoint agreement and exact cap', 'two full invented phases with paired geometry']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
