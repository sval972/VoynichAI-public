"""Separate witness pooling from unit switching in the fixed global copier."""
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
from tools import E1667 as exact

cert,prior = exact.cert,exact.prior
base,edits,encode,model = exact.base,exact.edits,exact.encode,exact.model
OUT = 'results/E1669'
REG = 'data/metadata/E1669_registration.json'
PROTOCOL = 'experiments/E1669_STOCK_POOLING_DECOMPOSITION_PROTOCOL.md'
CODE = 'tools/E1669.py'
SOURCE = exact.SOURCE
LIMIT = 45
CASES = {
    'ZL_MIXED_UNITS':('ZL_EVA_LITERAL','ZL_EVA_GROUPED'),
    'IT_MIXED_UNITS':('IT_EVA_LITERAL','IT_EVA_GROUPED'),
    'LITERAL_POOLED_WITNESSES':('ZL_EVA_LITERAL','IT_EVA_LITERAL'),
    'GROUPED_POOLED_WITNESSES':('ZL_EVA_GROUPED','IT_EVA_GROUPED'),
}


def exact_limit(rules,targets,seals,audit,budget):
    if len(seals)==44:
        trials,best,_ = exact.exact(rules,targets,seals,audit,budget)
        return trials,best
    assert len(seals)==45
    compiled = [sorted((exact.mask_of(a),exact.mask_of(b)) for a,b in row) for row in rules]
    required = exact.mask_of(targets)
    trials,solutions = [],[]
    for choice in product(*seals):
        seed = sorted(choice)
        reached = exact.closure(compiled,exact.mask_of(seed),budget)
        success = reached & required==required
        trials.append(dict(base=seed,base_reached=list(exact.members(reached)),zero=success))
        if success:
            solutions.append(seed)
    return trials,min(solutions) if solutions else None


def case(forms,links,anchors,audit,budget):
    inventory = set().union(*(set(words) for words in forms.values()))
    assert anchors<=inventory
    edges = set().union(*links)
    parts = sorted(edits.model.components(inventory,edges,audit),key=min)
    who,index,rules = cert.component_rules(parts,forms,budget)
    targets = {who[w] for w in anchors}
    locked,candidates,seals = cert.seals(rules,targets,audit,budget)
    seeds,reached,steps = cert.upper(rules,targets,seals,budget)
    low,high = len(seals),len(seeds)
    assert low<=high
    trials = None
    best = None
    state = prior.status(low,high)
    if state=='UNRESOLVED' and low in (44,45) and 2**sum(len(x)==2 for x in seals)<=64:
        trials,best = exact_limit(rules,targets,seals,audit,budget)
        if best is None:
            low,state = LIMIT+1,'EXCLUDED'
        else:
            high,state = len(best),'FEASIBLE'
    chosen = seeds if best is None else best
    seed_words = {min(parts[i]) for i in chosen}
    neighbors = {w:{w} for w in inventory}
    for a,b in edges:
        neighbors[a].add(b)
        neighbors[b].add(a)
    replay = model.fixed_point(seed_words,inventory,neighbors,index,True,audit,budget)
    assert anchors<=replay
    if best is None:
        assert replay==set().union(*(parts[i] for i in reached))
    components = [dict(id=i,identity=edits.word_hash(min(p)),types=len(p),
        type_digest=sha256(encode(sorted(p))).hexdigest(),
        anchors=sorted(edits.word_hash(w) for w in anchors.intersection(p)),
        rule_digest=sha256(encode(sorted((sorted(a),sorted(b)) for a,b in rules[i]))).hexdigest())
        for i,p in enumerate(parts)]
    return dict(status=state,lower=low,upper=high,types=len(inventory),edges=len(edges),components=components,
        targets=sorted(targets),all_sealed_singletons=sorted(locked),candidate_pairs=candidates,
        selected_seals=seals,greedy_steps=steps,exact_trials=trials,
        selected_seeds=list(chosen),seed_hashes=sorted(map(edits.word_hash,seed_words)),
        final_reached=sorted({who[w] for w in replay}))


def classify(rows):
    states = {r['status'] for r in rows}
    if 'FEASIBLE' in states:
        return 'SUFFICIENT'
    if states=={'EXCLUDED'}:
        return 'EXCLUDED'
    return 'UNRESOLVED'


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    membership,forms,_,union_edges,ledger,evidence = cert.prior.project(entries,audit,budget)
    anchors,positions,common = edits.paired_anchors(entries)
    links = {}
    for name,words in forms.items():
        budget()
        links[name] = {(a,b) for a,b in union_edges if a in words and b in words and edits.model.adjacent(words[a],words[b])}
        assert evidence[name]==dict(edges=len(links[name]),sha256=sha256(encode(sorted(links[name]))).hexdigest())
    if not owned:
        assert (len(membership),len(union_edges),len(anchors))==(3900,17489,1114)
        assert common==dict(common_loci=679,equal_complete_tails=441,
                            corroborated_types=1114,corroborated_positions=3063)
    results = {}
    for name,keys in CASES.items():
        result = case({k:forms[k] for k in keys},[links[k] for k in keys],anchors,audit,budget)
        results[name] = result | dict(worlds=list(keys))
        checkpoint(dict(case=name,lower=result['lower'],upper=result['upper'],status=result['status']))
    unit = classify([results[k] for k in ('ZL_MIXED_UNITS','IT_MIXED_UNITS')])
    witness = classify([results[k] for k in ('LITERAL_POOLED_WITNESSES','GROUPED_POOLED_WITNESSES')])
    outcome = ('BOTH_CHANGES_REQUIRED' if unit==witness=='EXCLUDED' else
               f'UNIT_{unit}_WITNESS_{witness}')
    return dict(outcome=outcome,unit_switching=unit,witness_pooling=witness,cases=results,
        common=common,agreement_positions=positions,edge_sets=evidence,identities=ledger,source_policy_counts=policy)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,cert.prior.prior.prior.working_set())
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
        return cert.prior.prior.prior.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def qualify():
    exact.qualify_exact()
    seals = [(i,) for i in range(45)]
    rules = [set() for _ in range(46)]
    trial,best = exact_limit(rules,set(range(46)),seals,False,lambda:None)
    assert best is None and len(trial)==1 and not trial[0]['zero']
    trial,best = exact_limit(rules,set(range(45)),seals,True,lambda:None)
    assert best==list(range(45)) and trial[0]['zero']
    assert classify([dict(status='FEASIBLE'),dict(status='EXCLUDED')])=='SUFFICIENT'
    assert classify([dict(status='EXCLUDED')]*2)=='EXCLUDED'
    assert classify([dict(status='UNRESOLVED'),dict(status='EXCLUDED')])=='UNRESOLVED'


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in prior.fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert set(r['cases'])==set(CASES) and r['unit_switching']==r['witness_pooling']=='SUFFICIENT'
    assert sum(map(len,r['identities'].values()))==2257
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['four correct intermediate stocks','distinct graph hashes','both exact fallback budgets',
                '3,900 types and 2,257 lines','independent stock replay','complete gzip and audit']))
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
