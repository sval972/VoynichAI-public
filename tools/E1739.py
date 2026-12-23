"""Combine width equivalence and a finite hidden-donor allowance."""
from hashlib import sha256
from itertools import combinations_with_replacement
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1737 as widths, E1738 as triples

pair,single,cut,cert = triples.pair,triples.single,triples.cut,triples.cert
base,edits,encode = triples.base,triples.edits,triples.encode
SOURCE = triples.SOURCE
OUT = 'results/E1739'
REG = 'data/metadata/E1739_registration.json'
PROTOCOL = 'experiments/E1739_WIDTH_EQUIVALENCE_HIDDEN_DONORS_PROTOCOL.md'
CODE = 'tools/E1739.py'


def profiles(seals,solo,pairs,three):
    lengths = sorted(set(solo)|set(pairs)|set(three)|{-3,-2,-1})
    two = [solo.get(a,0)+solo.get(b,0)+(pairs.get(a,0) if a==b else 0)
           for a,b in combinations_with_replacement(lengths,2)]
    cases = triples.length_cases(solo,pairs,three)
    c = (0,max(solo.values(),default=0),max(two,default=0),max(q['affected'] for q in cases))
    assert list(c)==sorted(c)
    result = {str(i):dict(affected_upper=min(seals,x),lower=max(0,seals-x),excludes=seals-x>45)
              for i,x in enumerate(c)}
    return result,[q for q in cases if q['affected']==c[-1]]


def world(words,targets,name,sign,audit,budget,checkpoint):
    mapping = {w:widths.normalize(w,sign,audit) for w in sorted(words)}
    universe = set(mapping.values())
    forms = {w:tuple(w) for w in universe}
    stable = {mapping[w] for w in targets}
    edges = edits.model.edges(forms,audit,budget)
    parts = sorted(edits.model.components(universe,edges,audit),key=min)
    who,index,rules = cert.component_rules(parts,{name:forms},budget)
    required = {who[w] for w in stable}
    _,_,seals = cert.seals(rules,required,audit,budget)
    blocks = [set().union(*(parts[j] for j in b)) for b in seals]
    e,f = single.routes(blocks,index,universe,single.ALPHABET,audit,budget)
    solo = triples.individual_by_length(e,f,audit,budget)
    def progress(z):
        checkpoint(dict(world=name,**z))
    _,pg = pair.dual_bound(blocks,audit,budget,progress)
    tg = triples.triple_bounds(pair.patterns(blocks),audit,budget,progress)
    results,worst = profiles(len(seals),solo,{r['length']:r['upper'] for r in pg},{n:r['upper'] for n,r in tg.items()})
    identity = [[edits.word_hash(w),edits.word_hash(m)] for w,m in mapping.items()]
    return dict(types=len(forms),edges=len(edges),target_types=len(stable),seals=seals,profile=results,
                solo={str(n):x for n,x in solo.items()},pair_graphs=pg,triple_graphs={str(n):z for n,z in tg.items()},
                worst_lengths=worst,full_map_sha=sha256(encode(identity)).hexdigest(),
                edges_sha=sha256(encode(sorted(edges))).hexdigest(),
                sealed_hashes=[[edits.word_hash(w) for w in sorted(b)] for b in blocks])


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    (join,split_rows),other = cut.gaps.parse(raw,split,folds,budget,owned)
    assert policy==other
    anchors,positions,common = edits.paired_anchors(entries)
    extra,stable,lineage = cut.extend(entries,join,split_rows,positions,audit,budget)
    words = {w for r in entries['ZL_EVA'].values() for w in r['tokens']}|extra
    if not owned:
        assert len(words)==3277 and stable==anchors
        assert lineage['stable_support']==dict(types=1114,groups=43,positions=3063)
    worlds = {}
    for m,sign in widths.MODES.items():
        z = world(words,stable,m,sign,audit,budget,checkpoint)
        worlds[m] = z
        checkpoint(dict(world=m,profile=z['profile']))
    if not owned:
        expected = {'LITERAL':(3277,8911,1114,57),'I_EQ':(3193,8734,1083,56),'E_EQ':(3100,8331,1054,51)}
        assert all((z['types'],z['edges'],z['target_types'],len(z['seals']))==expected[m] for m,z in worlds.items())
        assert [worlds['LITERAL']['profile'][str(j)]['lower'] for j in range(4)]==[57,55,50,47]
    verdicts = {m:{j:q['excludes'] for j,q in r['profile'].items()} for m,r in worlds.items()}
    status = 'COMBINED_I_EQ_EXCLUDED' if verdicts['I_EQ']['3'] else 'COMBINED_I_EQ_UNRESOLVED'
    return dict(outcome=status,decision=verdicts,worlds=worlds,common=common,scope=lineage,source_policy_counts=policy)


def qualify():
    widths.qualify()
    triples.qualify()
    p,_ = profiles(57,{7:2,8:1},{7:3},{7:4})
    assert [p[str(i)]['lower'] for i in range(4)]==[57,55,50,47]
    q,_ = profiles(2,{7:2},{7:3},{7:4})
    assert q['3']['lower']==0 and q['3']['affected_upper']==2


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,pair.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<240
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
        return pair.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for r,split,folds in widths.fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['worlds'])==3 and r['scope']['stable_support']['types']>=200
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['known width mapping and seal cases','three-parent exact proof and fallback','monotone budget bounds',
                'three full-size worlds and independent audit']))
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


if __name__=='__main__':
    main()
