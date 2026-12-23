"""Score matched cross-page edit donors against a fixed independent law."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1767 as prior, E1761 as known, E1784 as units

base, page, edits, aligned, encode = prior.base, prior.page, prior.edits, prior.aligned, prior.encode
SOURCE = prior.SOURCE
OUT = 'results/E1791'
REG = 'data/metadata/E1791_registration.json'
PROTOCOL = 'experiments/E1791_COMPANION_EDIT_FORECAST_PROTOCOL.md'
CODE = 'tools/E1791.py'
MODES = ('BASE', 'COMPANION_EDIT', 'OTHER_EDIT', 'COMPANION_EXACT')
ALPHA = prior.prior.WEIGHT


def neighbors(edges, p):
    links = defaultdict(list)
    for a,b in sorted(edges):
        if a in p and b in p:
            links[a].append(b)
            links[b].append(a)
    return dict(links)


def channel(counts, n, links, p, audit):
    denominators = {d:fsum(p[w] for w in links.get(d, ())) for d in counts}
    fallback = sum(counts[d] for d,s in denominators.items() if not s)/n
    sparse = Counter()
    if audit:
        covered = {w for d in counts for w in links.get(d, ())}
        for w in sorted(covered):
            sparse[w] = fsum(p[w]*counts[d]/(n*denominators[d]) for d in links[w] if d in counts)
    else:
        for d in sorted(counts):
            if denominators[d]:
                mass = counts[d]/(n*denominators[d])
                for w in links[d]:
                    sparse[w] += mass*p[w]
    assert abs(fallback+fsum(sparse.values())-1) < 1e-12
    return sparse, fallback


def prepare_context(p, links, counts, n, audit):
    c, o = [channel(h, n, links, p, audit) for h in counts]
    events = set(c[0]), set(o[0])
    means = []
    for s in events:
        base_mass = fsum(p[w] for w in sorted(s))
        extra = [fsum(d[w] for w in sorted(s))+f*base_mass for d,f in (c,o)]
        extra.append(sum(counts[0][w] for w in s)/n)
        means.append([base_mass,*[(1-ALPHA)*base_mass+ALPHA*x for x in extra]])
    return c,o,events,means


def predict(w, p, context, exact):
    c,o,events,means = context
    b = p[w]
    values = [d[w]+f*b for d,f in (c,o)] + [exact]
    q = [b,*[(1-ALPHA)*b+ALPHA*x for x in values]]
    return q, [int(w in s) for s in events], means


def aggregate(ledger, seed, audit):
    groups, hit_groups = defaultdict(list), set()
    for row in ledger:
        groups[row['group']].append(row)
        if any(row['events']):
            hit_groups.add(row['group'])
    n = len(ledger)
    hits = [sum(r['events'][j] for r in ledger) for j in range(2)]
    support = len(groups)>=20 and n>=500 and min(hits)>=100 and len(hit_groups)>=15
    boot = base.reference_bootstrap if audit else base.bootstrap
    contrasts, rates = {}, {}
    if support:
        for a,b in ((1,0),(2,0),(1,2),(2,1),(1,3),(2,3),(3,0)):
            vals = {g:fsum(log2(r['probabilities'][a]/r['probabilities'][b]) for r in z)/len(z)
                    for g,z in sorted(groups.items())}
            total = fsum(vals.values())
            stat = boot([dict(group=g,glyphs=1,gain_bits=x) for g,x in vals.items()],seed)['summary']
            omit = [(total-x)/(len(vals)-1) for x in vals.values()]
            contrasts[MODES[a]+'-'+MODES[b]] = dict(mean=total/len(vals), low=stat['low'], high=stat['high'],
                                                       deletion=[min(omit),max(omit)])
        for i,model in enumerate(MODES):
            rows = []
            for j in range(2):
                vals = [fsum(r['events'][j]-r['expected'][j][i] for r in z)/len(z) for z in groups.values()]
                total = fsum(vals)
                full = total/len(vals)
                omit = [(total-x)/(len(vals)-1) for x in vals]
                rows.append(dict(gap=full,deletion=[min(omit),max(omit)],
                                 calibrated=max(map(abs,[full,*omit]))<=.05))
            rates[model] = rows
    return dict(support=support, words=n, groups=len(groups), hits=hits,
                hit_groups=len(hit_groups), contrasts=contrasts, rates=rates, ledger=ledger)


def score(rows, fits, labels, graphs, seed, audit, budget):
    pages, group_cells, peers = defaultdict(list), defaultdict(lambda:defaultdict(list)), defaultdict(set)
    for r in rows:
        p,g,k = (r[x] for x in ('page','group','fold'))
        pages[p].append(r)
        if labels[g] in prior.annotation.LABELS:
            peers[k,labels[g]].add(g)
            group_cells[g][prior.cell(r,fits[k]['stock'])].append(r)
    ledgers = {m:[] for m in units.MODES}
    contexts, choices = [], {}
    for p,targets in sorted(pages.items()):
        budget()
        g,k = (targets[0][x] for x in ('group','fold'))
        assert all(r['group']==g and r['fold']==k for r in targets)
        label = labels[g]
        if label not in prior.annotation.LABELS:
            continue
        companion = {c:[r for r in z if r['page']!=p] for c,z in group_cells[g].items()}
        candidates = {h:group_cells[h] for h in sorted(peers[k,label]-{g})}
        other = prior.choose_group(companion,candidates,p,audit)
        if other is None:
            continue
        assert labels[other]==label and other!=g
        foreign = candidates[other]
        assert all(r['group']==g and r['page']!=p and r['fold']==k for z in companion.values() for r in z)
        assert all(r['group']==other and r['fold']==k for z in foreign.values() for r in z)
        choices[p] = dict(group=g,fold=k,label=label,other=other)
        tables = {}
        fit = fits[k]
        for r in targets:
            l,w = r['locus'],r['word']
            role,c,novel = prior.cell(r,fit['stock'])
            if novel:
                continue
            key = l,role,c
            if key not in tables:
                table, receipt = prior.matched_context(l,role,companion,foreign,fit,audit)
                match = table.get((c,False))
                if match is None:
                    tables[key] = None
                else:
                    counts,n,_ = match
                    graphs_by_mode = [graphs[k][m][role,c] for m in units.MODES]
                    p0 = graphs[k]['probabilities'][role,c]
                    tables[key] = (counts,n,p0,[prepare_context(p0,h,counts,n,audit) for h in graphs_by_mode])
                    contexts.append(dict(locus=l,role=role,kind=c,
                                         donor=next(z for z in receipt if z['kind']==c and not z['novel'])))
            if tables[key] is None:
                continue
            counts,n,p0,prepared = tables[key]
            for mode,context in zip(units.MODES,prepared,strict=True):
                probabilities,events,expected = predict(w,p0,context,counts[0][w]/n)
                ledgers[mode].append(dict(group=g,locus=l,i=r['i'],word_sha=edits.word_hash(w),
                                          probabilities=probabilities,events=events,expected=expected))
    return {m:aggregate(z,seed,audit) for m,z in ledgers.items()}, contexts, choices


def decision(views):
    panels = [z for view in views.values() for z in view['panels'].values()]
    if not all(z['support'] for z in panels):
        return 'UNASSESSABLE'
    def wins(z, k):
        q = z['contrasts'][k]
        return q['mean']>.02 and q['low']>1e-10 and q['deletion'][0]>1e-10
    def calibrated(z, name):
        return all(r['calibrated'] for r in z['rates'][name])
    if all(wins(z,'COMPANION_EDIT-BASE') and wins(z,'COMPANION_EDIT-OTHER_EDIT')
           and calibrated(z,'COMPANION_EDIT') for z in panels):
        return 'COMPANION_EDIT_FAVORED'
    if all(wins(z,'OTHER_EDIT-BASE') and wins(z,'OTHER_EDIT-COMPANION_EDIT')
           and calibrated(z,'OTHER_EDIT') for z in panels):
        return 'OTHER_EDIT_FAVORED'
    if all(wins(z,'COMPANION_EDIT-BASE') and wins(z,'OTHER_EDIT-BASE')
           and z['contrasts']['COMPANION_EDIT-OTHER_EDIT']['low']>-.01
           and z['contrasts']['COMPANION_EDIT-OTHER_EDIT']['high']<.01
           and all(calibrated(z,k) for k in MODES[1:3]) for z in panels):
        return 'BROAD_CONTEXT_COMPARABLE'
    return 'UNRESOLVED'


def evaluate(raw, frame, split, folds, audit, budget, checkpoint, owned):
    entries, policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(view,lines) in enumerate(entries.items()):
        labels, join_sha = prior.annotation.annotate(view,lines,frame)
        rows = prior.whole.project(lines,audit,budget)
        fits,graphs,training,identity = {},{},{},{}
        for held in sorted({r['fold'] for r in rows}):
            budget()
            fit, receipt = prior.prior.prior.fit([r for r in rows if r['fold']!=held],audit,budget)
            fits[held],training[str(held)] = fit,receipt
            stock = fit['stock']
            p = known.marginal(fit,stock,audit)
            assert all(abs(fsum(q.values())-1)<1e-12 for q in p.values())
            eva = edits.model.edges({w:w for w in stock},audit,budget)
            form = units.atomic_map(rows,lines,stock,held,audit)
            sta,zero = units.atomic_edges(form,audit,budget)
            graphs[held] = {m:{c:neighbors(h,x) for c,x in p.items()}
                            for m,h in zip(units.MODES,(eva,sta),strict=True)}
            graphs[held]['probabilities'] = p
            identity[str(held)] = dict(eva=len(eva),sta=len(sta),zero=len(zero),
                                      sha=sha256(encode([sorted(eva),sorted(sta)])).hexdigest())
        panels, contexts, choices = score(rows,fits,labels,graphs,1791000+100*i,audit,budget)
        assert len(panels['EVA']['ledger'])==len(panels['STA1']['ledger'])
        views[view] = dict(panels=panels,contexts=contexts,choices=choices,training=training,
                           graphs=identity,join_sha=join_sha)
        checkpoint(dict(view=view,panels={m:r['words'] for m,r in panels.items()}))
    status = decision(views)
    return dict(outcome=status,decision=dict(status=status),views=views,source_policy_counts=policy)


def qualify():
    p = dict(a=.1,b=.2,c=.3,d=.4)
    links = neighbors({('a','b'),('b','c')},p)
    counts = [Counter(a=1,d=1),Counter(b=2)]
    results = [prepare_context(p,links,counts,2,audit) for audit in (False,True)]
    for prepared in results:
        predictions = [predict(w,p,prepared,counts[0][w]/2)[0] for w in p]
        assert all(abs(fsum(z)-1)<1e-12 for z in zip(*predictions,strict=True))
        assert abs(predictions[1][1]-(.9*.2+.1*.6))<1e-12
        assert prepared[2]==({'b'},{'a','c'})
        assert abs(prepared[3][0][1]-predictions[1][1])<1e-12
    prior.qualify()


def run_once(sources,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress, (
             ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal:
            def checkpoint(row):
                progress.write(encode(row));progress.flush()
                assert progress.tell()<4*1024**2
            def start_read(path,digest):
                journal.write(encode(dict(path=path,sha256=digest)));journal.flush()
                consumed.append(path)
            (path,digest),(meta,h)=sources.items()
            start_read(path,digest)
            raw=edits.read_archive(path,digest,True)
            start_read(meta,h)
            with (ROOT/meta).open('rb') as f:
                blob=f.read(8*1024**2+1)
            assert len(blob)<=8*1024**2 and sha256(blob).hexdigest()==h
            result=evaluate(raw,json.loads(blob),split,folds,audit,budget,checkpoint,owned)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out=OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path,meta=out+'/invented.jsonl.gz',out+'/invented_annotation.json'
    joins,teachers,classification=[],defaultdict(dict),{}
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in prior.prior.fixture():
            f.write(encode(row))
            if not row['view'].endswith('|strict-v1'):
                continue
            source,g,l=(row[k] for k in ('source','folio_group','locus_id'))
            if g not in teachers[source]:
                label=prior.annotation.LABELS[(len(teachers[source])//5)%2]
                teachers[source][g]=label
                classification[source+':'+g]=dict(source=source,group=g,teacher=label,records=1,
                     L_codes=[label],L_states={'known':1},reason='ALL_KNOWN_SAME')
            joins.append(dict(view=source+'_EVA',source_index=len(joins),locus=l,page=l.rsplit('.',1)[0],
                              group=g,fold=row['fold']))
    base.write(meta,dict(passes=True,joins=joins,teachers=dict(teachers),classification=classification))
    sources={p:base.sha(p) for p in (path,meta)}
    for audit in (False,True):
        receipt=run_once(sources,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r=base.readgz(out+'/producer.json.gz')
    assert all(z['panels']['EVA']['words']>0 for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
               checks=['balanced donor selection','normalized edit and exact laws','no-neighbor fallback',
                       'event masses equal sums of word probabilities','full invented matched-frame audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit='--audit' in sys.argv
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1]
    reg=base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(
        ['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds=aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(SOURCE,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
