"""Test same-line recurrence across unfamiliar gaps at fixed inventories."""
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
from tools import E1889 as endpoints, E1862 as coupling

line = endpoints.line

base,page,edits,aligned,encode = line.base,line.page,line.edits,line.aligned,line.encode
spelling,effects = line.spelling,line.effects
SOURCE = line.SOURCE
OUT = 'results/E1894'
REG = 'data/metadata/E1894_registration.json'
PROTOCOL = 'experiments/E1894_GAP_INVENTORY_RECURRENCE_PROTOCOL.md'
CODE = 'tools/E1894.py'





fixture = line.fixture
PANELS = ('GAP','UNINTERRUPTED','ADJACENT')
EVENTS = ('one_edit','exact')
DRAWS = 499


def projection(rows):
    words = [r['word'] for r in rows]
    lines = defaultdict(list)
    page_cells,line_cells = defaultdict(list),defaultdict(list)
    for i,r in enumerate(rows):
        lines[r['locus']].append(i)
        if not r['novel']:
            shape = len(words[i]),r['role']
            page_cells[r['page'],*shape].append(i)
            line_cells[r['locus'],*shape].append(i)
    groups = defaultdict(lambda:{k:[] for k in PANELS})
    for ix in lines.values():
        ix.sort(key=lambda i:rows[i]['i'])
        start = rows[ix[0]]['i']
        group = rows[ix[0]]['group']
        unfamiliar = 0
        familiar = []
        for j,i in enumerate(ix):
            r = rows[i]
            assert r['i']==start+j and r['group']==group
            if r['novel']:
                unfamiliar += 1
            else:
                for earlier,count in familiar:
                    label = ('ADJACENT' if r['i']==rows[earlier]['i']+1 else
                             'GAP' if count<unfamiliar else 'UNINTERRUPTED')
                    groups[group][label].append((earlier,i))
                familiar.append((i,unfamiliar))
    return words,dict(groups),list(page_cells.values()),list(line_cells.values())


def event_totals(words,pairs,neighbors):
    exact = edits = 0
    for i,j in pairs:
        a,b = words[i],words[j]
        edits += b in neighbors[a]
        exact += a==b
    return edits,exact


def urn_rate(a,b,neighbors,audit):
    same = a is b
    denominator = len(a)*(len(b)-same)
    assert denominator>0
    if audit:
        exact = edits = 0
        for i,x in enumerate(a):
            for j,y in enumerate(b):
                if not same or i!=j:
                    exact += x==y
                    edits += spelling.one_edit(x,y,True)
    else:
        left,right = Counter(a),Counter(b)
        edits = sum(n*sum(right[y] for y in neighbors[x]) for x,n in left.items())
        exact = sum(n*(right[x]-same) for x,n in left.items())
    return edits/denominator,exact/denominator


def expected(words,groups,cells,neighbors,audit,budget):
    inventories = [tuple(words[i] for i in slots) for slots in cells]
    slot_cell = {i:k for k,slots in enumerate(cells) for i in slots}
    rates = {}
    totals = {}
    for g,panels in groups.items():
        budget()
        totals[g] = {}
        for panel,pairs in panels.items():
            contributions = [[],[]]
            shape_counts = Counter(tuple(sorted((slot_cell[i],slot_cell[j]))) for i,j in pairs)
            for key,n in shape_counts.items():
                if key not in rates:
                    a,b = (inventories[k] for k in key)
                    rates[key] = urn_rate(a,b,neighbors,audit)
                for c,r in zip(contributions,rates[key],strict=True):
                    c.append(n*r)
            totals[g][panel] = [fsum(c) for c in contributions]
    return totals


def shuffle_gaps(initial,groups,cells,neighbors,seed,budget):
    eligible = {g:p['GAP'] for g,p in groups.items() if p['GAP']}
    if not eligible:
        return []
    rng = Random(seed)
    active_slots = {i for edges in eligible.values() for pair in edges for i in pair}
    moving = [(ix,[initial[i] for i in ix]) for ix in cells if len(ix)>1 and active_slots.intersection(ix)]
    draws = []
    for _ in range(DRAWS):
        budget()
        words = initial.copy()
        for ix,inventory in moving:
            sample = inventory.copy()
            rng.shuffle(sample)
            for i,w in zip(ix,sample,strict=True):
                words[i] = w
        counts = [(event_totals(words,e,neighbors),len(e)) for e in eligible.values()]
        draws.append([fsum(n[j]/d for n,d in counts)/len(counts) for j in range(2)])
    return draws


def summarize(groups,observed,page_rates,line_rates,draws,seed,audit):
    panels = {}
    for pi,panel in enumerate(PANELS):
        sizes = {g:len(z[panel]) for g,z in groups.items() if z[panel]}
        n = len(sizes)
        metrics = {}
        for i,event in enumerate(EVENTS):
            if n<2:
                continue
            realized = {g:observed[g][panel][i]/d for g,d in sizes.items()}
            page = {g:page_rates[g][panel][i]/d for g,d in sizes.items()}
            line = {g:line_rates[g][panel][i]/d for g,d in sizes.items()}
            baseline = fsum(realized.values())/n
            residuals = ((realized,page),(realized,line),(line,page))
            differences = {k:effects.effect({g:a[g]-b[g] for g in sizes},seed+10*pi+3*i+j,audit)[0]
                           for j,(k,(a,b)) in enumerate(zip(('observed_minus_page','observed_minus_line',
                                                      'line_minus_page'),residuals,strict=True))}
            hits = sum(z[i]>=baseline-1e-14 for z in draws) if panel=='GAP' else None
            p_value = (1+hits)/(1+len(draws)) if hits is not None else None
            metrics[event] = dict(observed=baseline,page=fsum(page.values())/n,line=fsum(line.values())/n,
                                  differences=differences,page_upper_tail=p_value,
                                  events=sum(v[panel][i] for v in observed.values()))
        panels[panel] = dict(groups=n,pairs=sum(sizes.values()),events=metrics,
                             support=n>=20 and sum(sizes.values())>=200)
    return panels


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for vi,(view,source) in enumerate(entries.items()):
        rows = spelling.project(source,audit,budget)
        geo = [dict(locus=r['locus'],page=r['page'],group=r['group'],fold=r['fold'],role=r['role'],
                    width=len(r['word']),index=r['i']) for r in rows]
        words,groups,page_cells,line_cells = projection(rows)
        stock = {words[i] for cell in page_cells for i in cell}
        neighbors = {w:set(q) for w,q in coupling.neighbor_graph(stock,audit,budget).items()}
        def measured(pairs):
            if audit:
                return [sum(spelling.one_edit(words[i],words[j],True) for i,j in pairs),
                        sum(words[i]==words[j] for i,j in pairs)]
            return list(event_totals(words,pairs,neighbors))
        observed = {g:{panel:measured(pairs) for panel,pairs in z.items()} for g,z in groups.items()}
        page_rates = expected(words,groups,page_cells,neighbors,audit,budget)
        line_rates = expected(words,groups,line_cells,neighbors,audit,budget)
        checkpoint(dict(view=view,stage='expectations',groups=len(groups),rows=len(rows)))
        draws = shuffle_gaps(words,groups,page_cells,neighbors,1894000+100*vi,budget)
        panels = summarize(groups,observed,page_rates,line_rates,draws,1894100+100*vi,audit)
        counts = {g:{p:[len(pairs),*observed[g][p]] for p,pairs in z.items()} for g,z in groups.items()}
        views[view] = dict(rows=len(rows),geometry_sha=sha256(encode(geo)).hexdigest(),
                           panels=panels,counts=counts,page_shuffle_draws=draws)
        checkpoint(dict(view=view,stage='complete',draws=len(draws)))
    supported = all(v['panels']['GAP']['support'] for v in views.values())
    def excess(z):
        gap = z['differences']['observed_minus_page']
        return min(gap['mean'],*gap['deletion'])>.005 and gap['range'][0]>0 and z['page_upper_tail']<=.01
    def equivalent(z):
        gap = z['differences']['observed_minus_line']
        return max(abs(x) for x in [gap['mean'],*gap['deletion'],*gap['range']])<=.005
    page_rejected = [event for event in EVENTS if supported and all(
        excess(v['panels']['GAP']['events'][event]) for v in views.values())]
    line_covers = [event for event in page_rejected if all(
        equivalent(v['panels']['GAP']['events'][event]) for v in views.values())]
    status = ('UNASSESSABLE' if not supported else 'GAP_EXCESS_PAGE_CONTROLLED'
              if page_rejected else 'OPEN')
    return dict(outcome='GAP_INVENTORY_RECURRENCE_'+status,
                decision=dict(status=status,page_rejected=page_rejected,line_covers=line_covers),
                views=views,source_policy_counts=policy)


def qualify():
    endpoints.qualify()
    words = ['aa','ab','aa','ba','ab']
    rows = [dict(word=w,novel=i==1,locus='l',page='p',role=1,group='g',i=i) for i,w in enumerate(words)]
    x,groups,page,line = projection(rows)
    assert x==words and groups['g']['GAP']==[(0,2),(0,3),(0,4)]
    assert groups['g']['ADJACENT']==[(2,3),(3,4)] and groups['g']['UNINTERRUPTED']==[(2,4)]
    assert page==line==[[0,2,3,4]]
    graph = {w:set(q) for w,q in coupling.neighbor_graph(set(words),False,lambda:None).items()}
    a=('aa','aa','ab')
    assert urn_rate(a,a,graph,False)==urn_rate(a,a,graph,True)==(2/3,1/3)
    assert urn_rate(a,tuple(list(a)),graph,False)==urn_rate(a,tuple(list(a)),graph,True)==(4/9,5/9)
    want = expected(words,groups,page,graph,False,lambda:None)
    audited = expected(words,groups,page,graph,True,lambda:None)
    assert want==audited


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
            assert p['panels']['GAP']['support'] and len(p['page_shuffle_draws'])==DRAWS
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['gap and contiguous classification','same-cell and independent urn correction','both full-size invented phases']))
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
