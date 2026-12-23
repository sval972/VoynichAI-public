"""Rebuild the copying budget under one explicit run-width equivalence."""
from collections import Counter
from hashlib import sha256
from itertools import groupby
from pathlib import Path
import gzip
import json
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1676 as cut

base,edits,encode = cut.base,cut.edits,cut.encode
page = cut.prior.prior.prior.prior.prior
SOURCE = cut.SOURCE
OUT = 'results/E1737'
REG = 'data/metadata/E1737_registration.json'
PROTOCOL = 'experiments/E1737_WIDTH_EQUIVALENCE_COPY_STARTUP_PROTOCOL.md'
CODE = 'tools/E1737.py'
MODES = {'LITERAL':None,'I_EQ':'i','E_EQ':'e'}


def normalize(w,sign,audit):
    if not sign:
        return w
    if audit:
        groups = [(c,''.join(seq)) for c,seq in groupby(w)]
        chosen = [j for j,(c,_) in enumerate(groups) if c==sign]
        if len(chosen)!=1:
            return w
        j = chosen[0]
        if j==0 or j==len(groups)-1 or len(groups[j][1])!=2:
            return w
        return ''.join(x if i!=j else sign for i,(_,x) in enumerate(groups))
    hit = re.fullmatch(fr'([^{sign}]+){sign}{sign}([^{sign}]+)',w)
    return hit[1]+sign+hit[2] if hit else w


def world(words,targets,name,sign,audit,budget):
    mapping = {w:normalize(w,sign,audit) for w in sorted(words)}
    assert targets<=mapping.keys()
    forms = {w:tuple(w) for w in set(mapping.values())}
    stable = {mapping[w] for w in targets}
    edges = edits.model.edges(forms,audit,budget)
    result = cut.prior.world('ZL_'+name,forms,edges,stable,audit,budget)
    changed = [[edits.word_hash(w),edits.word_hash(m)] for w,m in mapping.items() if w!=m]
    identity = [[edits.word_hash(w),edits.word_hash(m)] for w,m in mapping.items()]
    collisions = Counter(mapping.values())
    return result | dict(target_types=len(stable),changed_types=len(changed),merged_stock_types=len(mapping)-len(forms),
         collision_classes=sum(n>1 for n in collisions.values()),changed_mapping=changed,
         merged_target_types=len(targets)-len(stable),full_map_sha=sha256(encode(identity)).hexdigest())


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    (join,split_rows),other = cut.gaps.parse(raw,split,folds,budget,owned)
    assert policy==other
    anchors,positions,common = edits.paired_anchors(entries)
    strict = {w for r in entries['ZL_EVA'].values() for w in r['tokens']}
    extra,stable,lineage = cut.extend(entries,join,split_rows,positions,audit,budget)
    stock = strict|extra
    if not owned:
        assert len(stock)==3277 and len(stable)==1114 and len(strict)==1923
        assert stable==anchors and common==dict(common_loci=679,equal_complete_tails=441,
                                              corroborated_types=1114,corroborated_positions=3063)
        assert lineage['stable_support']==dict(types=1114,groups=43,positions=3063)
        assert sum(lineage['pair_support'][k] for k in ('FIXED_TAIL','VARIABLE_TAIL'))==1211
    outcomes = {}
    for name,sign in MODES.items():
        result = world(stock,stable,name,sign,audit,budget)
        outcomes[name] = result
        checkpoint(dict(world=name,**{k:result[k] for k in ('lower','upper','status','types','edges','target_types')}))
    a = outcomes['LITERAL']
    if not owned:
        assert (a['lower'],a['upper'],a['types'],a['edges'])==(57,63,3277,8911)
    names = {m:r['status'] for m,r in outcomes.items()}
    status = ('I_EQ_FEASIBLE' if names['I_EQ']=='FEASIBLE' else 'I_EQ_EXCLUDED' if names['I_EQ']=='EXCLUDED'
              else 'I_EQ_UNRESOLVED')
    return dict(outcome=status,decision=names,worlds=outcomes,common=common,scope=lineage,source_policy_counts=policy,
                original_stock=len(stock),strict_stock=len(strict),optional_hashes=sorted(edits.word_hash(w) for w in extra-strict))


def qualify():
    cut.qualify()
    cut.prior.prior.qualify_seals()
    samples = {'daiin':'dain','dain':'dain','daiiin':'daiiin','iind':'iind','daiini':'daiini','daii':'daii'}
    for w,y in samples.items():
        assert normalize(w,'i',False)==normalize(w,'i',True)==y
        assert normalize(w,None,False)==w
    assert normalize('deel','e',False)=='del' and normalize('deel','e',True)=='del'
    assert [cut.prior.status(*x) for x in ((20,45),(46,50),(45,46))]==['FEASIBLE','EXCLUDED','UNRESOLVED']
    forms = {'dain','daiin','daiiin','deel','del','dap'}
    for audit in (False,True):
        q = world(forms,{'dain','daiin','del'},'I_EQ','i',audit,lambda:None)
        assert q['merged_target_types']==1 and q['merged_stock_types']==1


def fixture():
    table = str.maketrans({'b':'i','c':'e'})
    for r,split,folds in cut.fixture():
        yield r | {'tokens':[w.translate(table) for w in r['tokens']]},split,folds


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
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
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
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
        for r,split,folds in fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert sum(r['scope']['pair_support'].values())==1211 and r['scope']['stable_support']['types']>=200
    assert all(r['worlds'][m]['changed_types']>0 for m in ('I_EQ','E_EQ'))
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact equivalence and wider-run exclusions','explicit collisions','exact seals and budget endpoints',
                'full stable-cut projection and word-level replay']))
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
    split = base.load(cut.prior.prior.SPLIT)
    folds = base.load(cut.prior.prior.FOLDS)['folds']
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
