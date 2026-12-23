"""Resolve the fixed IT grouped seed budget by exhaustive certified enumeration."""
from collections import defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1666 as prior

base,edits,encode,model = prior.base,prior.edits,prior.encode,prior.model
cert = prior.prior
OUT = 'results/E1667'
REG = 'data/metadata/E1667_registration.json'
PROTOCOL = 'experiments/E1667_EXACT_FIXED_WORLD_STARTUP_PROTOCOL.md'
CODE = 'tools/E1667.py'
SOURCE = prior.SOURCE


def members(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length()-1
        mask ^= bit


def mask_of(items):
    return sum(1<<i for i in items)


def closure(rules,initial,budget):
    reached = initial
    while True:
        budget()
        more = 0
        for i,row in enumerate(rules):
            if not reached & (1<<i) and any(reached & a and reached & b for a,b in row):
                more |= 1<<i
        if not more:
            return reached
        reached |= more


def union_masks(keys,reach,all_seeds):
    result = 0
    for i in keys:
        result |= reach[i]
        if result==all_seeds:
            break
    return result


def simultaneous(rules,closed,budget):
    n = len(rules)
    all_seeds = (1<<n)-1
    reach = [all_seeds if closed & (1<<i) else 1<<i for i in range(n)]
    links = [tuple((tuple(members(a)),tuple(members(b))) for a,b in row) for row in rules]
    while True:
        budget()
        changed = False
        for i,row in enumerate(links):
            now = reach[i]
            if now==all_seeds:
                continue
            for a,b in row:
                now |= union_masks(a,reach,all_seeds) & union_masks(b,reach,all_seeds)
                if now==all_seeds:
                    break
            if now!=reach[i]:
                changed = True
                reach[i] = now
        if not changed:
            return reach


def independent(rules,closed,budget):
    watched = defaultdict(list)
    pending,outputs = [],[]
    n = len(rules)
    all_seeds = (1<<n)-1
    for i,row in enumerate(rules):
        if closed & (1<<i):
            continue
        for a,b in row:
            need = int(not a & closed)+2*int(not b & closed)
            assert need
            index = len(outputs)
            outputs.append(i)
            pending.append(need)
            for side,donors in ((1,a),(2,b)):
                if need & side:
                    for key in members(donors):
                        watched[key].append((index,side))
    reach = [all_seeds if closed & (1<<i) else 0 for i in range(n)]
    for seed in range(n):
        if seed%50==0:
            budget()
        if closed & (1<<seed):
            continue
        acquired = closed | (1<<seed)
        queue = [seed]
        changes = {}
        for component in queue:
            reach[component] |= 1<<seed
            for rule,side in watched[component]:
                target = outputs[rule]
                if acquired & (1<<target):
                    continue
                remaining = changes.get(rule,pending[rule]) & ~side
                changes[rule] = remaining
                if not remaining:
                    acquired |= 1<<target
                    queue.append(target)
    return reach


def exact(rules,targets,seals,audit,budget):
    compiled = [sorted((mask_of(a),mask_of(b)) for a,b in row) for row in rules]
    required = mask_of(targets)
    trials,solutions = [],[]
    for choice in product(*seals):
        budget()
        base = sorted(choice)
        initial = closure(compiled,mask_of(base),budget)
        reach = independent(compiled,initial,budget) if audit else simultaneous(compiled,initial,budget)
        successful = (1<<len(rules))-1
        for i in targets:
            successful &= reach[i]
        extra = list(members(successful))
        zero = initial & required==required
        if zero:
            solutions.append(tuple(base))
        elif extra:
            solutions.extend(tuple(sorted([*base,i])) for i in extra)
        digest = sha256(encode([format(x,'x') for x in reach])).hexdigest()
        trials.append(dict(base=base,base_reached=list(members(initial)),zero=zero,extra=extra,
                           reach_matrix_sha256=digest))
    selected = min(solutions,key=lambda x:(len(x),x)) if solutions else None
    return trials,selected,compiled


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    anchors,positions,common = edits.paired_anchors(entries)
    ledger,forms = {},{}
    for view in edits.VIEWS:
        rows = []
        for locus,row in sorted(entries[view].items()):
            budget()
            if view=='IT_EVA':
                for w,u in zip(row['tokens'],row['units'],strict=True):
                    assert forms.setdefault(w,tuple(u))==tuple(u)
            rows.append({k:row[k] for k in ('page','group','fold','role','unit_span_digest')} |
                       dict(locus=locus,word_hashes=[edits.word_hash(w) for w in row['tokens']],
                            grouped_sha256=sha256(encode(row['units'])).hexdigest()))
        ledger[view] = rows
    assert anchors <= forms.keys()
    edges = edits.model.edges(forms,audit,budget)
    parts = sorted(edits.model.components(set(forms),edges,audit),key=min)
    who,index,rules = cert.component_rules(parts,{'IT_EVA_GROUPED':forms},budget)
    targets = {who[w] for w in anchors}
    locked,pairs,seals = cert.seals(rules,targets,audit,budget)
    greedy,_,greedy_steps = cert.upper(rules,targets,seals,budget)
    if not owned:
        assert (len(forms),len(edges),len(parts),len(targets),len(seals),len(greedy))==(3744,16439,469,62,44,46)
        assert sum(len(x)==2 for x in seals)==5
        assert common==dict(common_loci=679,equal_complete_tails=441,
                            corroborated_types=1114,corroborated_positions=3063)
    checkpoint(dict(stage='SEALED',world='IT_EVA_GROUPED',lower=len(seals),upper=len(greedy),components=len(parts)))
    trials,best,compiled = exact(rules,targets,seals,audit,budget)
    assert len(trials)==2**sum(len(x)==2 for x in seals)
    optimum = len(greedy) if best is None else len(best)
    selected = greedy if best is None else list(best)
    literal_seeds = {min(parts[i]) for i in selected}
    reached = set(members(closure(compiled,mask_of(selected),budget)))
    assert targets<=reached
    neighbors = {w:{w} for w in forms}
    for a,b in edges:
        neighbors[a].add(b)
        neighbors[b].add(a)
    independent_reach = model.fixed_point(literal_seeds,set(forms),neighbors,index,True,audit,budget)
    assert independent_reach==set().union(*(parts[i] for i in reached))
    if not owned:
        assert optimum in (44,45,46)
    return dict(outcome='EXACT_FIXED_WORLD_FEASIBLE' if optimum<=45 else 'EXACT_FIXED_WORLD_EXCLUDED',
        optimum=optimum,world='IT_EVA_GROUPED',seals=seals,locked=sorted(locked),pairs=pairs,
        greedy_steps=greedy_steps,greedy_upper=len(greedy),all_trials=trials,
        optimal_seed_components=selected,optimal_seed_hashes=sorted(map(edits.word_hash,literal_seeds)),
        reached_components=sorted(reached),targets=sorted(targets),
        component_hashes=[edits.word_hash(min(p)) for p in parts],
        edge_sha256=sha256(encode(sorted(edges))).hexdigest(),
        fragment_rule_sha256=sha256(encode([sorted(row) for row in compiled])).hexdigest(),
        common=common,agreement_positions=positions,identities=ledger,source_policy_counts=policy)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,prior.prior.prior.prior.prior.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            raw = edits.read_archive(path,digest,True)
            result = evaluate(raw,split,folds,audit,budget,checkpoint,owned)
        budget()
        return prior.prior.prior.prior.prior.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def qualify_exact():
    noop = lambda:None
    rules = [set() for _ in range(469)]
    def f(*ids):
        return frozenset(ids)
    for i in range(39,49,2):
        rules[i].add((f(i+1),f(0)))
        rules[i+1].add((f(i),f(0)))
    rules[51].add((f(53,54),f(0)))
    rules[52].add((f(53,54),f(0)))
    for i in range(54,469):
        rules[i].add((f(i-1),f(i%39)))
    targets = set(range(49))|{51,52}
    _,_,seals = cert.seals(rules,targets,False,noop)
    assert len(seals)==44 and sum(len(x)==2 for x in seals)==5
    p,best,compiled = exact(rules,targets,seals,False,noop)
    assert (p,best)==exact(rules,targets,seals,True,noop)[:2]
    assert len(p)==32 and len(best)==45 and all(r['extra']==[53,54] and not r['zero'] for r in p)
    initial = closure(compiled,mask_of(p[0]['base']),noop)
    reach = simultaneous(compiled,initial,noop)
    for seed in (0,1,48,51,52,53,54,155,468):
        check = mask_of(i for i,x in enumerate(reach) if x & (1<<seed))
        assert check==closure(compiled,initial | (1<<seed),noop)
    for rules in ([[ (2,4) ],[(1,4)],[]],[[ (6,4) ],[(1,4)],[(1,2)]]):
        for mask in range(8):
            init = closure(rules,mask,noop)
            assert simultaneous(rules,init,noop)==independent(rules,init,noop)


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify_exact()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in prior.fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['32 seed bases and 469 extra choices','exact matrix vs independent queue','exhaustive small stocks',
                'one-extra witness and whole-word replay','2,257 invented lines','gzip and complete retention']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = base.load(cert.SPLIT),base.load(cert.FOLDS)['folds']
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__ == '__main__':
    main()
