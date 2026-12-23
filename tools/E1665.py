"""Bound global seeds for the observed edit-and-splice copier."""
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
from tools import E1619 as prior

base,edits,encode,model = prior.base,prior.edits,prior.encode,prior.model
OUT = 'results/E1665'
REG = 'data/metadata/E1665_registration.json'
PROTOCOL = 'experiments/E1665_GLOBAL_STARTUP_PROTOCOL.md'
CODE = 'tools/E1665.py'
SPLIT = 'data/metadata/folio_split.json'
FOLDS = 'data/metadata/E005_development_folds.json'


def component_rules(parts,forms,budget):
    who = {w:i for i,part in enumerate(parts) for w in part}
    index = model.index_fragments(forms)
    _,donors,recipes = index
    stocks = {k:frozenset(who[w] for w in words) for k,words in donors.items()}
    rules = [set() for _ in parts]
    for word,paths in sorted(recipes.items()):
        budget()
        rules[who[word]].update((stocks[left],stocks[right]) for left,right in paths)
    return who,index,rules


def seals(rules,targets,audit,budget):
    external = [{(a-{i},b-{i}) for a,b in row if a-{i} and b-{i}} for i,row in enumerate(rules)]
    locked = {i for i,row in enumerate(external) if not row}
    singles = locked & targets
    blockers = []
    for row in external:
        choices = [set(a if len(a)==1 else ()) | set(b if len(b)==1 else ()) for a,b in row]
        blockers.append(set.intersection(*choices) if choices else set())
    # Pairs of two sealed non-target singletons are irrelevant.
    candidates = set()
    for i,row in enumerate(blockers):
        for j in row:
            if i not in singles and j not in singles and (i in targets or j in targets):
                if j in locked or i in blockers[j]:
                    candidates.add(tuple(sorted((i,j))))
    if audit:
        def closed(pair):
            return all(not any(a-pair and b-pair for a,b in rules[i]) for i in pair)
        independent = set()
        for i in sorted(targets-singles):
            budget()
            for j in range(len(rules)):
                if i!=j and j not in singles and closed({i,j}):
                    independent.add(tuple(sorted((i,j))))
        assert independent==candidates
    selected = [(i,) for i in sorted(singles)]
    used = set(singles)
    for pair in sorted(candidates):
        if used.isdisjoint(pair):
            selected.append(pair)
            used.update(pair)
    for row in selected:
        block = set(row)
        assert block & targets and all(not (a-block and b-block) for i in row for a,b in rules[i])
    return locked,sorted(candidates),selected


def upper(rules,targets,sealed,budget):
    seeds = sorted({min(i for i in block) for block in sealed})
    reached = set(seeds)
    steps = [dict(seeds=seeds[:],rounds=[])]
    while True:
        while True:
            budget()
            added = [i for i,row in enumerate(rules) if i not in reached and
                     any(a & reached and b & reached for a,b in row)]
            if not added:
                break
            steps[-1]['rounds'].append(added)
            reached.update(added)
        if targets <= reached:
            break
        seed = min(targets-reached)
        seeds.append(seed)
        reached.add(seed)
        steps.append(dict(seeds=[seed],rounds=[]))
    return seeds,reached,steps


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    membership,forms,neighbors,edges,ledger,evidence = prior.project(entries,audit,budget)
    anchors,positions,common = edits.paired_anchors(entries)
    parts = sorted(edits.model.components(set(membership),edges,audit),key=min)
    who,index,rules = component_rules(parts,forms,budget)
    targets = {who[w] for w in anchors}
    groups = set().union(*membership.values())
    if not owned:
        assert (len(membership),len(edges),len(parts),len(groups))==(3900,17489,501,45)
        assert common==dict(common_loci=679,equal_complete_tails=441,
                            corroborated_types=1114,corroborated_positions=3063)
    checkpoint(dict(stage='GRAPH',types=len(membership),components=len(parts),target_components=len(targets)))
    locked,candidates,selected = seals(rules,targets,audit,budget)
    checkpoint(dict(stage='LOWER',sealed_singletons=len(locked & targets),sealed_pairs=len(candidates),
                    certified_lower=len(selected)))
    seeds,reached,steps = upper(rules,targets,selected,budget)
    seed_words = [min(parts[i]) for i in seeds]
    if audit:
        literal = model.fixed_point(set(seed_words),set(membership),neighbors,index,True,True,budget)
        assert literal==set().union(*(parts[i] for i in reached))
    budget_count = len(groups)
    lower,upper_bound = len(selected),len(seeds)
    assert lower<=upper_bound
    outcome = ('GLOBAL_BUDGET_EXCLUDED' if lower>budget_count else
               'GLOBAL_BUDGET_FEASIBLE' if upper_bound<=budget_count else 'UNRESOLVED_GLOBAL_BUDGET')
    component_rows = []
    for i,part in enumerate(parts):
        raw_rules = sorted((sorted(a),sorted(b)) for a,b in rules[i])
        component_rows.append(dict(id=i,identity=edits.word_hash(min(part)),
             types=[edits.word_hash(w) for w in sorted(part)],
             anchors=[edits.word_hash(w) for w in sorted(set(part) & anchors)],
             rules=len(raw_rules),rule_sha256=sha256(encode(raw_rules)).hexdigest()))
    return dict(outcome=outcome,budget=budget_count,lower=lower,upper=upper_bound,
        targets=sorted(targets),locked_singletons=sorted(locked),candidate_pairs=candidates,sealed=selected,
        seed_types=[edits.word_hash(w) for w in seed_words],steps=steps,final_reached=sorted(reached),
        components=component_rows,total_types=len(membership),total_edit_edges=len(edges),
        common=common,agreement_positions=positions,identities=ledger,edge_sets=evidence,source_policy_counts=policy)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,prior.prior.prior.working_set())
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
        return prior.prior.prior.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def qualify_seals():
    a,b,c,d = map(frozenset,({0},{1},{2},{3}))
    rules = [set(),{(c,d)},{(b,d)},{(a,b)}]
    targets = {0,1,2}
    args = (rules,targets)
    locked,pairs,selected = seals(*args,False,lambda:None)
    assert (locked,pairs,selected)==seals(*args,True,lambda:None)
    assert (locked,pairs,selected)==({0},[(1,2),(1,3)],[(0,),(1,2)])
    seeds,reached,steps = upper(rules,targets,selected,lambda:None)
    assert seeds==[0,1] and reached==set(range(4)) and steps[-1]['rounds']==[[3],[2]]
    index = model.index_fragments({'A':{'aaaabbbb':tuple('aaaabbbb'),'aaaacccc':tuple('aaaacccc')},
                                   'B':{'ddddbbbb':tuple('ddddbbbb')}})
    stock = {'aaaacccc','ddddbbbb'}
    neighbors = {w:{w} for w in stock|{'aaaabbbb'}}
    assert model.fixed_point(stock,stock|{'aaaabbbb'},neighbors,index,True,True,lambda:None)==stock


def full_fixture():
    template,_,_ = prior.fixture()
    prototypes = {}
    for line in template.splitlines():
        row = json.loads(line)
        prototypes.setdefault(row['source'],row)
    alphabet = 'abcdy'
    dictionary = [''.join(x) for x in product(alphabet,repeat=6)][:3900]
    split = {f'f{100+i}':dict(split='train',pages=[f'f{100+i}r']) for i in range(45)}
    folds = {g:i%5 for i,g in enumerate(split)}
    for source,lines in (('ZL',682),('IT',1575)):
        for i in range(lines):
            group = f'f{100+i%45}'
            words = [dictionary[(i*7+j)%3900] for j in range(8)]
            units = [['A'+str(alphabet.index(c)+1) for c in w] for w in words]
            spans = [[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(s)] for s in units]
            row = prototypes[source] | dict(locus_id=f'{group}r.{i+1}',folio_group=group,fold=folds[group],
                source_line_start=i+1,source_line_end=i+1,tokens=words,units=units,spans=spans)
            yield row,split,folds


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify_seals()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as target:
        for row,split,folds in full_fixture():
            target.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    p = base.readgz(out+'/producer.json.gz')
    assert p['total_types']==3900 and sum(map(len,p['identities'].values()))==2257
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['sealed singles and mutual pairs','no cross-world splice','component and literal upper closure',
                '3,900 invented types and 2,257 lines','gzip and complete retained audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==prior.SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = base.load(SPLIT),base.load(FOLDS)['folds']
    print(json.dumps(run_once(*next(iter(prior.SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__ == '__main__':
    main()
