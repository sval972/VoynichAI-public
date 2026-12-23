"""Test continuity into exactly scoped reused validation with fixed literal donors."""
from hashlib import sha256
from pathlib import Path
import gzip
import json
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1654 as release, E1666 as fixture_source, E1667 as exact
from tools.E1519_cost import working_set
from tools.E1580 import finalize

adapter,scope = release.adapter,release.scope
base,edits,encode,model,cert = exact.base,exact.edits,exact.encode,exact.model,exact.cert
TRAIN = exact.SOURCE
OUT = 'results/E1678'
REG = 'data/metadata/E1678_registration.json'
AUTH = 'data/metadata/E1678_standing_authority_application.json'
PROTOCOL = 'experiments/E1678_REUSED_VAL_STOCK_CONTINUITY_PROTOCOL.md'
CODE = 'tools/E1678.py'
NEXT = 'experiments/20261107_POST_E1678_TRAIN_PRESELECTION.md'
TAG = 'VAL_EXPOSED_NEVER_TRAIN_DESIGN'


def train(raw,split,folds,grant,audit,budget,owned=False):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    stock,receipts = {},{}
    for view,rows in entries.items():
        words,identities = set(),[]
        for locus,r in sorted(rows.items()):
            budget()
            assert r['group'] not in grant['groups'] and split[r['group']]['split']=='train'
            tail = r['tokens'][1:]
            assert all(re.fullmatch('[a-z]+',w) for w in tail)
            words.update(tail)
            identities.append({k:r[k] for k in ('page','group','fold','role')} |
                              dict(locus=locus,tail_hash=sha256(encode(tail)).hexdigest(),words=len(tail)))
        n = sum(r['words'] for r in identities)
        assert owned or n=={'ZL_EVA':5000,'IT_EVA':12676}[view]
        stock[view] = words
        receipts[view] = dict(lines=identities,words=n,types=sorted(edits.word_hash(w) for w in words))
    return stock,dict(views=receipts,source_policy_counts=policy)


def project(read,grant,split,audit,budget,checkpoint,owned=False):
    views,receipt = {},{}
    for view in adapter.VIEWS:
        rows = adapter.ledger(read(view),grant,split,audit)
        lines,identities,excluded,n = {},[],[],0
        for r in rows:
            budget()
            assert r['analysis_role']=='validation' and r['locus'] not in lines
            words = r['tail'].split(' ')
            n += len(words)
            identities.append({k:r[k] for k in ('locus','page','group','source_index','analysis_role')} |
                              dict(tail_hash=sha256(encode(words)).hexdigest(),words=len(words)))
            lines[r['locus']] = (r['page'],r['group'],words)
            excluded.extend([r['locus'],i,edits.word_hash(w)] for i,w in enumerate(words,1)
                            if not re.fullmatch('[a-z]+',w))
        groups = {r['group'] for r in rows}
        if not owned:
            l,num,_,g = adapter.EXPECTED[view]
            assert (len(rows),n,len(groups))==(l,num,g) and groups==set(grant['groups'])
        views[view] = lines
        receipt[view] = dict(lines=identities,excluded=excluded,words=n,groups=sorted(groups),role=TAG)
        checkpoint(dict(view=view,lines=len(lines),words=n,excluded=len(excluded),role=TAG))
    a,b = [views[v] for v in adapter.VIEWS]
    agreed,positions,groups,common = set(),[],set(),0
    for locus in sorted(a.keys() & b.keys()):
        p,g,x = a[locus]
        q,h,y = b[locus]
        assert (p,g)==(q,h)
        if x!=y:
            continue
        common += 1
        for i,w in enumerate(x,1):
            if re.fullmatch('[a-z]+',w):
                agreed.add(w)
                groups.add(g)
                positions.append([locus,p,g,i,edits.word_hash(w)])
    support = dict(targets=len(agreed),groups=len(groups),positions=len(positions),agreed_lines=common)
    stock = {v:{w for _,_,words in rows.values() for w in words if re.fullmatch('[a-z]+',w)}
             for v,rows in views.items()}
    assert all(agreed<=w for w in stock.values())
    return stock,agreed,dict(views=receipt,anchor_positions=positions,support=support,role=TAG)


def stock_case(name,train_words,query_words,targets,audit,budget):
    universe = train_words|query_words
    forms = {w:tuple(w) for w in universe}
    edges = edits.model.edges(forms,audit,budget)
    parts = sorted(edits.model.components(universe,edges,audit),key=min)
    who,index,rules = cert.component_rules(parts,{name:forms},budget)
    compiled = [sorted((exact.mask_of(a),exact.mask_of(b)) for a,b in row) for row in rules]
    free_initial = {who[w] for w in train_words}
    free = exact.closure(compiled,exact.mask_of(free_initial),budget)
    free_set = set(exact.members(free))
    all_targets = {who[w] for w in targets}
    remaining = all_targets-free_set
    locked,pairs,_ = cert.seals(rules,remaining,audit,budget)
    seals = [(i,) for i in sorted(locked & remaining)]
    used = free_set | (locked & remaining)
    for pair in pairs:
        if used.isdisjoint(pair):
            seals.append(pair)
            used.update(pair)
    paid = sorted(min(row) for row in seals)
    reached = exact.closure(compiled,free|exact.mask_of(paid),budget)
    required = exact.mask_of(all_targets)
    while required & ~reached:
        seed = next(exact.members(required & ~reached))
        paid.append(seed)
        reached = exact.closure(compiled,reached | (1<<seed),budget)
    neighbors = {w:{w} for w in universe}
    for a,b in edges:
        neighbors[a].add(b)
        neighbors[b].add(a)
    paid_words = {min(parts[i]) for i in paid}
    raw_replay = model.fixed_point(train_words|paid_words,universe,neighbors,index,True,audit,budget)
    assert raw_replay==set().union(*(parts[i] for i in exact.members(reached)))
    assert targets <= raw_replay
    lower,upper = len(seals),len(paid)
    assert lower<=upper
    components = [dict(identity=edits.word_hash(min(p)),words=len(p),
                    type_digest=sha256(encode(sorted(p))).hexdigest(),
                    target_hashes=sorted(edits.word_hash(w) for w in targets.intersection(p))) for p in parts]
    return dict(lower=lower,upper=upper,train_types=len(train_words),query_types=len(query_words),
                union_types=len(universe),edges=len(edges),edge_hash=sha256(encode(sorted(edges))).hexdigest(),
                components=components,free_initial=sorted(free_initial),free_closure=sorted(free_set),
                target_components=sorted(all_targets),unreached_target_components=sorted(remaining),
                candidate_pairs=pairs,selected_seals=seals,paid_seed_components=paid,
                paid_seed_hashes=sorted(edits.word_hash(w) for w in paid_words),reached=list(exact.members(reached)),
                role=TAG)


def evaluate(train_words,train_receipt,read,grant,split,audit,budget,checkpoint,owned=False,limits=(100,8)):
    query,targets,r = project(read,grant,split,audit,budget,checkpoint,owned)
    s = r['support']
    if s['targets']<limits[0] or s['groups']<limits[1]:
        return r | dict(outcome='UNASSESSABLE_REUSED_STOCK_SUPPORT',train=train_receipt)
    cases = {}
    for v in adapter.VIEWS:
        cases[v] = stock_case(v,train_words[v],query[v],targets,audit,budget)
        checkpoint(dict(view=v,lower=cases[v]['lower'],upper=cases[v]['upper'],role=TAG))
    limit = len(grant['groups'])
    outcome = ('BOTH_FIXED_STOCKS_EXCLUDED' if all(c['lower']>limit for c in cases.values()) else
               'BOTH_FIXED_STOCKS_FEASIBLE' if all(c['upper']<=limit for c in cases.values()) else
               'UNRESOLVED_REUSED_STOCK_CONTINUITY')
    return r | dict(outcome=outcome,budget=limit,cases=cases,train=train_receipt)


def run_once(train_source,protected,grant,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,role=TAG))
    def budget():
        nonlocal peak
        peak = max(peak,working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress, (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            def log_pass(path,digest,role):
                budget()
                assert path not in consumed
                journal.write(encode(dict(path=path,sha256=digest,role=role)))
                journal.flush()
                consumed.append(path)
            path,digest = next(iter(train_source.items()))
            log_pass(path,digest,'DERIVED_TRAIN')
            stock,receipt = train(edits.read_archive(path,digest,True),split,folds,grant,audit,budget,owned)
            checkpoint(dict(stage='FULL_TRAIN_STOCK_COMPLETE',sha256=sha256(encode(receipt)).hexdigest()))
            def read(v):
                path,digest = protected[v]
                log_pass(path,digest,TAG)
                return scope.transport.read_once(path,digest)
            result = evaluate(stock,receipt,read,grant,split,audit,budget,checkpoint,owned)
            assert set(consumed)==set(train_source)|{p for p,_ in protected.values()}
        budget()
        return finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True,role=TAG))
        raise


def fake_query(view,groups):
    count = 307 if view=='ZL_EVA' else 702
    def word(i):
        return 'q'+''.join('abcde'[(i//5**j)%5] for j in range(5))+'y'
    for i in range(count):
        group = groups[i%len(groups)]
        page = group+'rv'[(i//len(groups))%2]
        n = 6+int(i<180) if i<307 else 7+int(i<650)
        for j in range(n):
            w = word(i*7+j)
            yield dict(source_index=i+1,locus=f'{page}.{i+1}',index=j+1,page=page,group=group,
                       base=list(w),role='UNUSED',q=False,y='UNUSED',excluded=False,analysis_role='validation')


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(protected_payload_reads=0))
    adapter.qualify_scope()
    for mode in (False,True):
        row = stock_case('OWNED',{'aaaa','bbbb'},{'aaab','cccc'},{'aaab','cccc'},mode,lambda:None)
        assert row['lower']==row['upper']==1 and row['unreached_target_components']
    path = out+'/invented_train.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in fixture_source.fixture():
            f.write(encode(row))
    train_source = {path:base.sha(path)}
    groups = [f'f{200+i}' for i in range(17)]
    pages = [g+side for g in groups for side in ('r','v')]
    grant = dict(groups=groups,pages=pages)
    for g in groups:
        split[g] = dict(split='validation',pages=[g+'r',g+'v'])
    protected = {}
    for v in adapter.VIEWS:
        p = out+'/'+v+'.jsonl.gz'
        with gzip.open(ROOT/p,'xb') as f:
            for row in fake_query(v,groups):
                f.write((json.dumps(row,separators=(',',':'))+'\n').encode())
        protected[v] = p,base.sha(p)
    raw = b'{"source_index":1,"locus":"f200r.1","index":1,"page":"f200r","group":"outside","base":INVALID}\n'
    for audit in (False,True):
        try:
            adapter.ledger(raw,grant,split,audit)
        except (ValueError,AssertionError) as error:
            assert not isinstance(error,json.JSONDecodeError)
        else:
            raise AssertionError('OUTSIDE_ROLE_DECODED')
        receipt = run_once(train_source,protected,grant,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert r['support']['targets']>=100 and len(r['cases'])==2
    get = lambda v:scope.transport.read_once(*protected[v])
    low = evaluate({},{},get,grant,split,False,lambda:None,lambda _:None,True,(999999,8))
    assert low['outcome']=='UNASSESSABLE_REUSED_STOCK_SUPPORT' and 'cases' not in low
    base.write(out+'/qualification.json',dict(status='PASS',protected_payload_reads=0,complete=receipt,
        checks=['exact standing-scope adapter','wrong role before spelling','known free closure and required seed',
                'full owned train and query envelopes','support refusal','retained complete audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg,grant,auth = base.load(REG),base.load(adapter.GRANT),base.load(AUTH)
    scope.check_scope(reg,grant,auth)
    assert reg['train_sources']==TRAIN and reg['role']==TAG
    assert auth['question_item_id']==grant['question_item_id']
    assert auth['standing_grant_sha256']==base.sha(adapter.GRANT)
    assert auth['registration_sha256']==base.sha(REG) and auth['code_sha256']==base.sha(CODE)
    assert not (set(reg['bindings']) & (set(grant['sources'])|set(TRAIN)))
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,AUTH,PROTOCOL,CODE,NEXT):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = base.load(cert.SPLIT),base.load(cert.FOLDS)['folds']
    protected = {v:(scope.val_path(v),grant['sources'][scope.val_path(v)]) for v in adapter.VIEWS}
    print(json.dumps(run_once(TRAIN,protected,grant,split,folds,OUT,audit,freeze)))


if __name__ == '__main__':
    main()
