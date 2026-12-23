"""Transport the frozen literal whole-tail bound within the standing EVA grant."""
from hashlib import sha256
from pathlib import Path
from collections import defaultdict
from itertools import combinations
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1794 as whole_tail, E1753 as route

model,prior,matched = whole_tail.normalized,whole_tail.prior,whole_tail.matched
base,page,edits,encode = whole_tail.base,whole_tail.page,whole_tail.edits,whole_tail.encode
adapter,scope,setup,TAG = route.adapter,route.scope,route.setup,route.TAG
SOURCE,MODES = whole_tail.SOURCE,whole_tail.MODES
OUT = 'results/E1795'
REG = 'data/metadata/E1795_registration.json'
AUTH = 'data/metadata/E1795_standing_authority_application.json'
PROTOCOL = 'experiments/E1795_REUSED_WHOLE_TAIL_EDIT_TRANSPORT_PROTOCOL.md'
NEXT = 'experiments/20261108_POST_E1795_TRAIN_PRESELECTION.md'
CODE = 'tools/E1795.py'


def train(raw,split,folds,grant,audit,budget,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    fits,info = {},{}
    for v in adapter.VIEWS:
        rows = matched.whole.project(entries[v],audit,budget)
        groups = sorted({r['group'] for r in rows})
        assert not (set(groups)&set(grant['groups'])) and all(split[g]['split']=='train' for g in groups)
        fits[v],_ = matched.prior.fit(rows,audit,budget)
        info[v] = dict(groups=groups,words=len(rows))
    stock = set.intersection(*(f['stock'] for f in fits.values()))
    original = {w:tuple(w) for w in stock}
    reduced = model.map_forms(original,{},False)
    maps = dict(zip(MODES,(original,reduced),strict=True))
    graphs = {k:model.graph(set(m.values()),audit,budget) for k,m in maps.items()}
    laws = {}
    for v,f in fits.items():
        p = prior.learned.marginal(f,stock,audit)
        laws[v] = {}
        for mode,mapping in maps.items():
            edges = graphs[mode]
            adjacency = prior.prior.neighbors(edges)
            laws[v][mode] = {c:prior.prior.moments(model.pushforward(x,mapping,audit),edges,adjacency,audit)
                             for c,x in p.items()}
        info[v]['exact_law_moments'] = {m:[[list(c),str(a),str(b)] for c,(a,b) in sorted(z.items())]
                                       for m,z in laws[v].items()}
    receipt = dict(views=info,source_policy_counts=policy,protected_reads=0,known_types=len(stock),
                   stock_sha256=sha256(encode(sorted(map(edits.word_hash,stock)))).hexdigest(),
                   graphs={k:dict(edges=len(z),sha256=sha256(encode(sorted(z))).hexdigest()) for k,z in graphs.items()})
    return stock,maps,graphs,laws,receipt


def capacity(pages,identity,original,mapping,old_graph,graph,laws,audit,budget):
    cells = defaultdict(dict)
    transitions = [0]*9
    for p,lines in sorted(pages.items()):
        budget()
        for c in sorted(set().union(*(set(z) for z in lines.values()))):
            inventories = [z[c] for z in lines.values() if c in z]
            if len(inventories)<2:
                continue
            t = model.transition(inventories,original,mapping,old_graph,graph,audit)
            n = sum(t)
            assert n==sum(a.total()*b.total() for a,b in combinations(inventories,2))
            h,e = [sum(t[j::3]) for j in (0,1)]
            cap = prior.relaxed.geometry([r.total() for r in inventories])[0]
            cells[identity[p]][p,*c] = (n,h,e,cap,*laws[c])
            transitions = [a+b for a,b in zip(transitions,t,strict=True)]
    groups = prior.prior.group_data(cells)
    n,h,e = [sum(r['counts'][i] for r in groups.values()) for i in range(3)]
    support = len(groups)>=12 and n>=2000 and h>=50 and e>=50
    panels = {}
    if support:
        for omit in (None,*groups):
            budget()
            subset = [r for g,r in groups.items() if g!=omit]
            a,b,c = [prior.prior.panel(subset,guard,audit) for guard in (-prior.prior.GUARD,0,prior.prior.GUARD)]
            panels[omit or 'FULL'] = b|dict(stable=a['status']==b['status']==c['status'])
    return dict(role=TAG,groups=len(groups),counts=[n,h,e],support=support,
                panels=panels,transitions=transitions)


def compare(lines,receipts,shared,stock,maps,graphs,laws,audit,budget,checkpoint):
    synthetic_first = {v:{l:dict(group=g,page=p,tokens=[None,*tail]) for l,(g,p,tail) in z.items()}
                       for v,z in lines.items()}
    sites,agreement = whole_tail.shared_tails(*synthetic_first.values(),audit)
    assert agreement['equal_tails']==len(shared) and {l for l,_ in sites}==set(shared)
    rows = {v:route.query.project(lines[v],receipts[v],audit) for v in adapter.VIEWS}
    scope_rows = [{(r['locus'],r['i']):(r['word'],r['role'],bool(r['kind']),r['group'],r['page'])
                   for r in z if (r['locus'],r['i']) in sites} for z in rows.values()]
    assert scope_rows[0]==scope_rows[1] and scope_rows[0].keys()==sites
    views = {}
    for v,z in rows.items():
        pages,identity = model.projection(z,sites,stock)
        views[v] = {m:capacity(pages,identity,maps['RAW'],maps[m],graphs['RAW'],graphs[m],laws[v][m],
                               audit,budget) for m in MODES}
        checkpoint(dict(view=v,role=TAG,shared_slots=len(sites),counts={m:r['counts'] for m,r in views[v].items()}))
    for m in MODES:
        assert len({tuple(z[m]['counts']) for z in views.values()})==1
    variants = {m:prior.prior.decision({v:z[m] for v,z in views.items()}) for m in MODES}
    statuses = set(variants.values())
    status = 'UNRESOLVED_REUSED_WHOLE_TAIL_EDIT'
    if statuses=={'ROBUST_ONE_EDIT_EXCESS'}:
        status = 'REUSED_WHOLE_TAIL_EDIT_EXCESS'
    elif statuses=={'COPY_EDIT_CAPACITY_OPEN'}:
        status = 'REUSED_WHOLE_TAIL_COPY_CAPACITY_OPEN'
    elif 'UNASSESSABLE' in statuses:
        status = 'UNASSESSABLE_REUSED_WHOLE_TAIL_EDIT'
    return status,variants,views,agreement


def run_once(protected,train_source,grant,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,role=TAG))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress, (
             ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal:
            def checkpoint(row):
                progress.write(encode(row));progress.flush()
                assert progress.tell()<4*1024**2
            def mark(path,digest,role):
                assert path not in consumed
                journal.write(encode(dict(path=path,sha256=digest,role=role)));journal.flush()
                consumed.append(path)
            p,h = next(iter(train_source.items()))
            mark(p,h,'DERIVED_TRAIN')
            stock,maps,graphs,laws,fit = train(edits.read_archive(p,h,True),split,folds,grant,audit,budget,owned)
            fit_path = f'{out}/{phase}_train_fit.json'
            base.write(fit_path,fit)
            checkpoint(dict(stage='TRAIN_FIT_COMPLETE',fit_sha=base.sha(fit_path)))
            def read(view):
                p,h = protected[view]
                mark(p,h,TAG)
                return scope.transport.read_once(p,h)
            lines,identities,shared = route.query.authorized.transport.query_lines(read,grant,split,audit,budget,checkpoint,owned)
            status,variants,views,agreement = compare(lines,identities,shared,stock,maps,graphs,laws,
                                                       audit,budget,checkpoint)
            sources = {v:dict(lines=len(r['lines']),words=r['words'],groups=r['groups'],
                              identity_sha256=sha256(encode(r['lines'])).hexdigest(),role=TAG)
                       for v,r in identities.items()}
            result = dict(outcome=status,decision=dict(status=status,variants=variants),role=TAG,views=views,
                          agreement=agreement,train=fit,query=sources)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(role=TAG,freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(protected_payload_reads=0))
    whole_tail.qualify()
    p = out+'/invented_train.jsonl.gz'
    stocks = defaultdict(set)
    with gzip.open(ROOT/p,'xb') as f:
        for row,split,folds in whole_tail.bound.fixture():
            f.write(encode(row))
            if row['view'].endswith('|strict-v1'):
                stocks[row['source']].update(row['tokens'][1:])
    words = sorted(set.intersection(*stocks.values()))
    assert len(words)>1
    train_source = {p:base.sha(p)}
    groups = [f'f{400+i}' for i in range(17)]
    pages = [g+face for g in groups for face in ('r','v')]
    grant = dict(groups=groups,pages=pages)
    for g in groups:
        split[g] = dict(split='validation',pages=[g+'r',g+'v'])
    protected = {}
    for v in adapter.VIEWS:
        p = out+'/'+v+'.jsonl.gz'
        with gzip.open(ROOT/p,'xb') as f:
            for row in route.query.authorized.transport.transport.fake_query(v,groups):
                h = sha256(encode([row['locus'],row['index']])).digest()
                row['base'] = list(words[int.from_bytes(h[:4],'big')%len(words)])
                f.write((json.dumps(row,separators=(',',':'))+'\n').encode())
        protected[v] = p,base.sha(p)
    invalid = b'{"source_index":1,"locus":"f400r.1","index":1,"page":"f400r","group":"outside","base":INVALID}\n'
    for audit in (False,True):
        try:
            adapter.ledger(invalid,grant,split,audit)
        except (ValueError,AssertionError) as error:
            assert not isinstance(error,json.JSONDecodeError)
        else:
            raise AssertionError('OUTSIDE_ROLE_DECODED')
        receipt = run_once(protected,train_source,grant,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert r['agreement']['equal_tails']>0 and all(z['RAW']['counts'][0]>0 for z in r['views'].values())
    assert r['train']['protected_reads']==0 and all(z['role']==TAG for z in r['query'].values())
    base.write(out+'/qualification.json',dict(status='PASS',protected_payload_reads=0,complete=receipt,
          checks=['role refusal before spelling','TRAIN law frozen before query','paired whole-tail identity',
                  'normalized exact-copy bounds','full invented roster audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg,grant,auth = base.load(REG),base.load(adapter.GRANT),base.load(AUTH)
    scope.check_scope(reg,grant,auth)
    assert reg['role']==auth['role']==TAG and reg['train_sources']==SOURCE
    assert auth['question_item_id']==grant['question_item_id'] and auth['standing_grant_sha256']==base.sha(adapter.GRANT)
    assert auth['registration_sha256']==base.sha(REG) and auth['code_sha256']==base.sha(CODE)
    assert auth['preselected_train_sha256']==base.sha(NEXT)
    assert not (set(reg['bindings'])&(set(grant['sources'])|set(SOURCE)))
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(
        ['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,AUTH,PROTOCOL,CODE,NEXT):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = setup.layout_metadata()
    protected = {v:(scope.val_path(v),grant['sources'][scope.val_path(v)]) for v in adapter.VIEWS}
    print(json.dumps(run_once(protected,SOURCE,grant,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
