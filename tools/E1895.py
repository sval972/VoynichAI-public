"""Compare interrupted and uninterrupted pairs in matched page and slot strata."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1894 as inventory, E1889 as endpoints, E1862 as coupling

line = endpoints.line

base,page,edits,aligned,encode = line.base,line.page,line.edits,line.aligned,line.encode
spelling,effects = line.spelling,line.effects
SOURCE = line.SOURCE
OUT = 'results/E1895'
REG = 'data/metadata/E1895_registration.json'
PROTOCOL = 'experiments/E1895_MATCHED_GAP_RECURRENCE_PROTOCOL.md'
CODE = 'tools/E1895.py'






fixture = line.fixture
DRAWS = inventory.DRAWS
EVENTS = inventory.EVENTS
CLASSES = ('UNINTERRUPTED','GAP')


def matching(rows,groups):
    matched = {}
    eligible = {}
    for g,panels in groups.items():
        by_shape = defaultdict(lambda:[[],[]])
        for cl,label in enumerate(CLASSES):
            for i,j in panels[label]:
                a,b = rows[i],rows[j]
                assert a['page']==b['page'] and a['locus']==b['locus']
                key = a['page'],len(a['word']),len(b['word']),a['role'],b['role'],b['i']-a['i']
                by_shape[key][cl].append((i,j))
        matched[g] = {k:z for k,z in sorted(by_shape.items()) if all(z)}
        eligible[g] = [len(panels[k]) for k in CLASSES]
    return {g:z for g,z in matched.items() if z},eligible


def weighted_values(strata,measure):
    group_weight = sum(min(map(len,edges)) for edges in strata.values())
    weighted = [[[],[]],[[],[]]]
    for edges in strata.values():
        w = min(map(len,edges))
        for buckets,pairs in zip(weighted,edges,strict=True):
            totals = measure(pairs)
            for i in range(2):
                buckets[i].append(w*totals[i]/len(pairs))
    return [[fsum(a)/group_weight for a in panel] for panel in weighted]


def make_line_reference(words,line_cells,neighbors,audit):
    owner = {i:k for k,slots in enumerate(line_cells) for i in slots}
    urns = [tuple(words[i] for i in slots) for slots in line_cells]
    cache = {}
    def measure(pairs):
        counts = Counter(tuple(sorted((owner[i],owner[j]))) for i,j in pairs)
        for a,b in counts:
            if (a,b) not in cache:
                cache[a,b] = inventory.urn_rate(urns[a],urns[b],neighbors,audit)
        return [fsum(n*cache[k][i] for k,n in counts.items()) for i in range(2)]
    return measure


def permutation(words,matched,cells,neighbors,seed,budget):
    rng = Random(seed)
    active = {i for strata in matched.values() for pair_lists in strata.values()
              for pairs in pair_lists for pair in pairs for i in pair}
    moving = [(slots,[words[i] for i in slots]) for slots in cells
              if len(slots)>1 and active.intersection(slots)]
    out = []
    for _ in range(DRAWS):
        budget()
        shuffled=words.copy()
        for slots,available in moving:
            drawn=available.copy()
            rng.shuffle(drawn)
            for i,w in zip(slots,drawn,strict=True):
                shuffled[i]=w
        measure=lambda pairs:inventory.event_totals(shuffled,pairs,neighbors)
        rates=[weighted_values(strata,measure) for strata in matched.values()]
        out.append([fsum(a[i]-b[i] for a,b in rates)/len(rates) for i in range(2)])
    return out


def summarize(observed,line,draws,seed,audit):
    results = {}
    for i,event in enumerate(EVENTS):
        op = {g:z[0][i]-z[1][i] for g,z in observed.items()}
        lp = {g:z[0][i]-z[1][i] for g,z in line.items()}
        n=len(op)
        point=fsum(op.values())/n
        effects_by_reference = {}
        for j,(name,values) in enumerate((
                ('observed',op),('line_expected',lp),('observed_minus_line',{g:op[g]-lp[g] for g in op}))):
            effects_by_reference[name]=effects.effect(values,seed+4*i+j,audit)[0]
        results[event]=dict(
            observed_class=[fsum(z[j][i] for z in observed.values())/n for j in range(2)],
            line_expected_class=[fsum(z[j][i] for z in line.values())/n for j in range(2)],
            effects=effects_by_reference,
            page_upper_tail=(1+sum(z[i]>=point-1e-14 for z in draws))/(1+len(draws)))
    return results


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,(view,source) in enumerate(entries.items()):
        rows=spelling.project(source,audit,budget)
        geo=[dict(locus=r['locus'],page=r['page'],group=r['group'],fold=r['fold'],role=r['role'],
                  width=len(r['word']),index=r['i']) for r in rows]
        words,groups,page_cells,line_cells=inventory.projection(rows)
        matched,eligible=matching(rows,groups)
        counts={g:dict(strata=len(strata),pairs=[sum(len(z[i]) for z in strata.values()) for i in range(2)],
                       matched_weight=sum(min(map(len,z)) for z in strata.values()))
                for g,strata in matched.items()}
        groups_supported=len(matched)
        pair_weight=sum(z['matched_weight'] for z in counts.values())
        support=groups_supported>=20 and pair_weight>=200
        checkpoint(dict(view=view,stage='matched',groups=groups_supported,pair_weight=pair_weight))
        results,draws,observed,line = {},[],{},{}
        if support:
            stock={words[i] for z in page_cells for i in z}
            neighbors={w:set(q) for w,q in coupling.neighbor_graph(stock,audit,budget).items()}
            line_reference=make_line_reference(words,line_cells,neighbors,audit)
            def actual(pairs):
                if audit:
                    return (sum(spelling.one_edit(words[i],words[j],True) for i,j in pairs),
                            sum(words[i]==words[j] for i,j in pairs))
                return inventory.event_totals(words,pairs,neighbors)
            observed={g:weighted_values(z,actual) for g,z in matched.items()}
            line={g:weighted_values(z,line_reference) for g,z in matched.items()}
            draws=permutation(words,matched,page_cells,neighbors,1895000+100*vi,budget)
            results=summarize(observed,line,draws,1895100+100*vi,audit)
        views[view]=dict(support=support,groups=groups_supported,matched_weight=pair_weight,counts=counts,
                         eligible=eligible,geometry_sha=sha256(encode(geo)).hexdigest(),rows=len(rows),
                         group_observed=observed,group_line=line,results=results,page_shuffle_draws=draws)
        checkpoint(dict(view=view,stage='complete',draws=len(draws)))
    supported=all(z['support'] for z in views.values())
    def page_pass(z):
        p=z['effects']['observed']
        return min(p['mean'],*p['deletion'])>.005 and p['range'][0]>0 and z['page_upper_tail']<=.01
    def line_pass(z):
        p=z['effects']['observed_minus_line']
        return max(abs(x) for x in [p['mean'],*p['deletion'],*p['range']])<=.005
    lower_at_gap=[e for e in EVENTS if supported and all(page_pass(z['results'][e]) for z in views.values())]
    line_covers=[e for e in lower_at_gap if all(line_pass(z['results'][e]) for z in views.values())]
    status=('UNASSESSABLE' if not supported else 'LOWER_AT_GAP' if lower_at_gap else 'OPEN')
    return dict(outcome='MATCHED_GAP_RECURRENCE_'+status,
                decision=dict(status=status,lower_at_gap=lower_at_gap,line_covers=line_covers),
                views=views,source_policy_counts=policy)


def qualify():
    inventory.qualify()
    words=['a','b','a','a','b','b','c','a','c']
    rows=[dict(word=w,novel=i==1,locus='a' if i<3 else 'b' if i<6 else 'u',
               page='p' if i<6 else 'q',role=1,group='g',i=i%3) for i,w in enumerate(words)]
    actual,groups,page,line=inventory.projection(rows)
    comparable,eligible=matching(rows,groups)
    assert actual==words and eligible=={'g':[2,1]}
    strata=comparable['g']
    assert list(strata.values())==[[[(3,5)],[(0,2)]]]
    graph={w:set(q) for w,q in coupling.neighbor_graph(set(words),False,lambda:None).items()}
    assert weighted_values(strata,lambda pairs:inventory.event_totals(words,pairs,graph))==[[1.,0.],[0.,1.]]
    ref=make_line_reference(words,line,graph,True)
    assert weighted_values(strata,ref)==[[2/3,1/3],[0.,1.]]
    observed = {'g':[[1.,0.],[0.,1.]],'h':[[.8,.2],[.2,.8]]}
    line_rates = {'g':[[2/3,1/3],[0.,1.]],'h':[[.6,.4],[.4,.6]]}
    null = [[0.,0.]]*DRAWS
    result = summarize(observed,line_rates,null,1895,False)
    assert result==summarize(observed,line_rates,null,1895,True)
    assert result['one_edit']['page_upper_tail']==1/(1+DRAWS)
    assert result['exact']['page_upper_tail']==1.


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<300
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result)) <= 16*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as f:
            for r,split,folds in fixture():
                f.write(encode(r))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        r = base.readgz(out+'/producer.json.gz')
        assert len(r['views'])==2
        for name,p in r['views'].items():
            assert p['rows']>=(5000 if name.startswith('ZL') else 12676)
            assert p['counts']
            assert bool(p['page_shuffle_draws'])==p['support']
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['page width role and distance matching','matched rates and line reference','both full-size invented phases']))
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
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
