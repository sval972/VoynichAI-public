"""Bound first entry into disjoint sealed sets from one free hidden word."""
from collections import defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path
import gzip
import json
import string
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1676 as prior

base,edits,encode = prior.base,prior.edits,prior.encode
cert = prior.prior.prior
SOURCE = prior.SOURCE
OUT = 'results/E1677'
REG = 'data/metadata/E1677_registration.json'
PROTOCOL = 'experiments/E1677_SINGLE_HIDDEN_DONOR_BOUND_PROTOCOL.md'
CODE = 'tools/E1677.py'
ALPHABET = string.ascii_lowercase
LIMIT = 45


def neighbors(word,alphabet,audit):
    if audit:
        w = list(word)
        for i in range(len(w)+1):
            for c in alphabet:
                yield ''.join([*w[:i],c,*w[i:]])
            if i<len(w):
                yield ''.join([*w[:i],*w[i+1:]])
                for c in alphabet:
                    if c!=w[i]:
                        yield ''.join([*w[:i],c,*w[i+1:]])
    else:
        for i,c in enumerate(word):
            yield word[:i]+word[i+1:]
            for v in alphabet:
                if v!=c:
                    yield word[:i]+v+word[i+1:]
        for i in range(len(word)+1):
            for v in alphabet:
                yield word[:i]+v+word[i:]


def routes(blocks,index,universe,alphabet,audit,budget):
    _,donors,recipes = index
    edit_hits = defaultdict(int)
    fragments = defaultdict(lambda:(defaultdict(int),defaultdict(int)))
    for j,block in enumerate(blocks):
        flag = 1<<j
        for w in sorted(block):
            budget()
            for h in neighbors(w,alphabet,audit):
                if h and h not in universe:
                    edit_hits[h] |= flag
            for left,right in recipes.get(w,()):
                outside_l,outside_r = donors[left]-block,donors[right]-block
                assert not (outside_l and outside_r)
                a,b = fragments[len(w)]
                if outside_r:
                    a[''.join(left[4])] |= flag
                if outside_l:
                    b[''.join(right[4])] |= flag
    return edit_hits,fragments


def union_matches(word,patterns,suffix):
    match = 0
    for i in range(1,len(word)+1):
        match |= patterns.get(word[-i:] if suffix else word[:i],0)
    return match


def compatible(prefix,suffix,length,audit):
    offset = length-len(suffix)
    if audit:
        table = dict(enumerate(prefix))
        return all(table.get(offset+i,c)==c for i,c in enumerate(suffix))
    if offset>=len(prefix):
        return True
    overlap = len(prefix)-offset
    return prefix[-overlap:]==suffix[:overlap]


def bound(edit_hits,fragments,audit,budget):
    best_exact,best_splice = (0,None),(0,None)
    candidate_digest = sha256()
    for i,(word,hit) in enumerate(sorted(edit_hits.items())):
        if i%500==0:
            budget()
        a,b = fragments.get(len(word),({},{}))
        mask = hit | union_matches(word,a,False) | union_matches(word,b,True)
        n = mask.bit_count()
        candidate_digest.update(encode([edits.word_hash(word),format(mask,'x')]))
        if n>best_exact[0]:
            best_exact = n,dict(word_sha256=edits.word_hash(word),length=len(word),
                                coverage=format(mask,'x'),edit_only=format(hit,'x'))
    summary = []
    for length,(prefix,suffix) in sorted(fragments.items()):
        pre = {w:union_matches(w,prefix,False) for w in ('',*sorted(prefix))}
        suf = {w:union_matches(w,suffix,True) for w in ('',*sorted(suffix))}
        compatible_pairs = 0
        for p,a in pre.items():
            budget()
            for s,b in suf.items():
                if compatible(p,s,length,audit):
                    compatible_pairs += 1
                    mask = a|b
                    n = mask.bit_count()
                    if n>best_splice[0]:
                        best_splice = n,dict(length=length,prefix_length=len(p),suffix_length=len(s),
                            prefix_sha256=edits.word_hash(p),suffix_sha256=edits.word_hash(s),coverage=format(mask,'x'))
        summary.append(dict(length=length,prefixes=len(prefix),suffixes=len(suffix),compatible_pairs=compatible_pairs,
            constraint_sha256=sha256(encode([{w:format(k,'x') for w,k in sorted(x.items())} for x in (prefix,suffix)])).hexdigest()))
    return dict(upper=max(best_exact[0],best_splice[0]),edit_and_splice=best_exact,splice_only_upper=best_splice,
                edit_candidates=len(edit_hits),candidate_sha256=candidate_digest.hexdigest(),patterns=summary)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    (joined,split_rows),second = prior.gaps.parse(raw,split,folds,budget,owned)
    assert policy==second
    anchors,positions,common = edits.paired_anchors(entries)
    extra,stable,lineage = prior.extend(entries,joined,split_rows,positions,audit,budget)
    assert stable<=anchors
    universe = {w for r in entries['ZL_EVA'].values() for w in r['tokens']}|extra
    forms = {w:tuple(w) for w in universe}
    edges = edits.model.edges(forms,audit,budget)
    parts = sorted(edits.model.components(universe,edges,audit),key=min)
    who,index,rules = cert.component_rules(parts,{prior.VIEW:forms},budget)
    targets = {who[w] for w in stable}
    locked,candidates,selected = cert.seals(rules,targets,audit,budget)
    blocks = [set().union(*(parts[j] for j in row)) for row in selected]
    if not owned:
        assert (len(universe),len(edges),len(stable),len(blocks))==(3277,8911,1114,57)
        assert stable==anchors and lineage['stable_support']==dict(types=1114,groups=43,positions=3063)
    checkpoint(dict(stage='SEALED',seals=len(blocks),types=len(universe),target_types=len(stable)))
    edit_hits,fragments = routes(blocks,index,universe,ALPHABET,audit,budget)
    checkpoint(dict(stage='ROUTES',edit_candidates=len(edit_hits),splice_lengths=len(fragments)))
    coverage = bound(edit_hits,fragments,audit,budget)
    lower = len(blocks)-coverage['upper']
    outcome = 'ONE_HIDDEN_DONOR_INSUFFICIENT' if lower>LIMIT else 'UNRESOLVED_SINGLE_HIDDEN_DONOR'
    return dict(outcome=outcome,observed_seed_lower=lower,budget=LIMIT,coverage=coverage,
        sealed=selected,locked=sorted(locked),candidate_pairs=candidates,
        sealed_types=[[edits.word_hash(w) for w in sorted(b)] for b in blocks],
        common=common,types=len(universe),edges=len(edges),
        edge_sha256=sha256(encode(sorted(edges))).hexdigest(),source_policy_counts=policy,**lineage)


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
            result = evaluate(edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        return cert.prior.prior.prior.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def qualify():
    alphabet = 'abc'
    universe = {'aaaa','aabb','aacc','bbaa','ccbb','ccca','bbca'}
    forms = {w:tuple(w) for w in universe}
    edges = edits.model.edges(forms)
    parts = sorted(edits.model.components(universe,edges),key=min)
    _,index,rules = cert.component_rules(parts,{'LITERAL':forms},lambda:None)
    _,_,selected = cert.seals(rules,set(range(len(parts))),True,lambda:None)
    blocks = [set().union(*(parts[i] for i in row)) for row in selected]
    assert blocks
    for a in universe:
        assert set(neighbors(a,alphabet,False))==set(neighbors(a,alphabet,True))
    observed = []
    for audit in (False,True):
        edit_hits,patterns = routes(blocks,index,universe,alphabet,audit,lambda:None)
        reference = 0
        for n in range(1,6):
            for letters in product(alphabet,repeat=n):
                h = ''.join(letters)
                if h in universe:
                    continue
                found = 0
                for j,b in enumerate(blocks):
                    outside = universe-b
                    first = any(edits.model.adjacent(h,w) for w in b)
                    splice = any(len(w)==len(h)==len(other) and
                        any(w in (h[:cut]+other[cut:],other[:cut]+h[cut:]) for cut in range(2,len(w)-1))
                        for w in b for other in outside)
                    if first or splice:
                        found |= 1<<j
                x,y = patterns.get(n,({},{}))
                assert found==(edit_hits.get(h,0)|union_matches(h,x,False)|union_matches(h,y,True))
                reference = max(reference,found.bit_count())
        row = bound(edit_hits,patterns,audit,lambda:None)
        assert reference>0 and row['upper']>=reference
        observed.append(row)
    assert observed[0]==observed[1]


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
    assert r['stable_support']['types']>=200 and sum(r['pair_support'].values())==1211
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exhaustive hidden-word outcomes','seals and outside splice donors','independent edit and overlap checks',
                'full strict stock and 1,211 cut pairs','actual gzip and complete audit']))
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
    split,folds = base.load(cert.SPLIT),base.load(cert.FOLDS)['folds']
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__ == '__main__':
    main()
