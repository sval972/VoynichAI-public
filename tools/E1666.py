"""Test global startup budgets without switching witness or counting convention."""
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1665 as prior

base,edits,encode,model = prior.base,prior.edits,prior.encode,prior.model
OUT = 'results/E1666'
REG = 'data/metadata/E1666_registration.json'
PROTOCOL = 'experiments/E1666_FIXED_WORLD_STARTUP_PROTOCOL.md'
CODE = 'tools/E1666.py'
SOURCE = prior.prior.SOURCE
LIMIT = 45


def status(lo,hi):
    return 'FEASIBLE' if hi<=LIMIT else 'EXCLUDED' if lo>LIMIT else 'UNRESOLVED'


def outcome(results):
    values = {k:v['status'] for k,v in results.items()}
    if any(all(values[v+'_'+c]=='FEASIBLE' for v in edits.VIEWS) for c in ('LITERAL','GROUPED')):
        return 'FIXED_CONVENTION_FEASIBLE'
    if all(s=='EXCLUDED' for s in values.values()):
        return 'ALL_FIXED_WORLDS_EXCLUDED'
    if {'FEASIBLE','EXCLUDED'}<=set(values.values()):
        return 'WORLD_DEPENDENT'
    return 'UNRESOLVED_FIXED_WORLD_BUDGET'


def world(name,forms,edges,anchors,audit,budget):
    parts = sorted(edits.model.components(set(forms),edges,audit),key=min)
    who,index,rules = prior.component_rules(parts,{name:forms},budget)
    targets = {who[w] for w in anchors}
    locked,pairs,sealed = prior.seals(rules,targets,audit,budget)
    seeds,reached,steps = prior.upper(rules,targets,sealed,budget)
    words = [min(parts[i]) for i in seeds]
    if audit:
        neighbors = {w:{w} for w in forms}
        for a,b in edges:
            neighbors[a].add(b)
            neighbors[b].add(a)
        literal = model.fixed_point(set(words),set(forms),neighbors,index,True,True,budget)
        assert literal==set().union(*(parts[i] for i in reached))
    lo,hi = len(sealed),len(seeds)
    assert lo<=hi
    rows = []
    for i,p in enumerate(parts):
        encoded = sorted((sorted(a),sorted(b)) for a,b in rules[i])
        rows.append(dict(id=i,identity=edits.word_hash(min(p)),types=[edits.word_hash(w) for w in sorted(p)],
                         anchors=[edits.word_hash(w) for w in sorted(anchors.intersection(p))],
                         rule_count=len(encoded),rule_sha256=sha256(encode(encoded)).hexdigest()))
    return dict(lower=lo,upper=hi,status=status(lo,hi),full_singleton_lower=len(locked),
        full_vocabulary_excluded=len(locked)>LIMIT,types=len(forms),edges=len(edges),
        edge_sha256=sha256(encode(sorted(edges))).hexdigest(),target_components=sorted(targets),
        locked_singletons=sorted(locked),candidate_pairs=pairs,selected_seals=sealed,
        seed_types=[edits.word_hash(w) for w in words],closure_steps=steps,final_reached=sorted(reached),components=rows)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    anchors,positions,common = edits.paired_anchors(entries)
    results,ledger,union_words,union_edges = {},{},set(),set()
    for view in edits.VIEWS:
        grouped,lines = {},[]
        for locus,row in sorted(entries[view].items()):
            budget()
            for w,u in zip(row['tokens'],row['units'],strict=True):
                assert grouped.setdefault(w,tuple(u))==tuple(u)
            lines.append({k:row[k] for k in ('page','group','fold','role','unit_span_digest')} |
                         dict(locus=locus,word_hashes=[edits.word_hash(w) for w in row['tokens']],
                              grouped_sha256=sha256(encode(row['units'])).hexdigest()))
        assert anchors <= grouped.keys()
        ledger[view] = lines
        union_words.update(grouped)
        forms_by_convention = {'LITERAL':{w:tuple(w) for w in grouped},'GROUPED':grouped}
        for convention,forms in forms_by_convention.items():
            name = view+'_'+convention
            edges = edits.model.edges(forms,audit,budget)
            union_edges.update(edges)
            results[name] = world(name,forms,edges,anchors,audit,budget)
            checkpoint(dict(world=name,**{k:results[name][k] for k in ('types','edges','status','lower','upper','full_singleton_lower')}))
    if not owned:
        assert len(union_words)==3900 and len(union_edges)==17489
        assert common==dict(common_loci=679,equal_complete_tails=441,
                            corroborated_types=1114,corroborated_positions=3063)
    return dict(outcome=outcome(results),budget=LIMIT,worlds=results,
        union_types=len(union_words),union_edges=len(union_edges),
        common=common,agreement_positions=positions,identities=ledger,source_policy_counts=policy)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,prior.prior.prior.prior.working_set())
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
        return prior.prior.prior.prior.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def fixture():
    alphabet = 'abcdy'
    for row,split,folds in prior.full_fixture():
        words = [w+'y'*(int(sha256(w.encode()).hexdigest()[:4],16)%6) for w in row['tokens']]
        assert len(set(words))==len(words)
        units = [['A'+str(alphabet.index(c)+1) for c in w] for w in words]
        spans = [[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(s)] for s in units]
        yield row | dict(tokens=words,units=units,spans=spans),split,folds


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    prior.qualify_seals()
    assert [status(*x) for x in ((20,45),(46,50),(45,46))]==['FEASIBLE','EXCLUDED','UNRESOLVED']
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['worlds'])==4 and r['union_types']==3900 and sum(map(len,r['identities'].values()))==2257
    assert r['common']['equal_complete_tails']==682
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['four isolated worlds','agreed anchors preserved','exact edges and splice seals','word-level upper replay',
                'threshold boundaries','3,900 types','2,257 lines','full retention and audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = base.load(prior.SPLIT),base.load(prior.FOLDS)['folds']
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__ == '__main__':
    main()
