"""Contrast physical and ordinary word gaps at equal conditioning features."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import pairwise, product
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1930 as onset

base, page, encode = onset.base, onset.page, onset.encode
context, markers = onset.context, onset.markers
SOURCE, LINKS = onset.SOURCE, onset.LINKS
OUT = "results/E1931"
REG = "data/metadata/E1931_registration.json"
PROTOCOL = "experiments/E1931_PHYSICAL_WORD_ONSET_PROTOCOL.md"
CODE = "tools/E1931.py"
ALPHABET = onset.previous.ALPHABET
ROLES = ("PHYSICAL", "INTERNAL")
MODELS = ("GAP", *ROLES)
MARGIN = .02
PRIOR = 20


@dataclass(frozen=True)
class Site:
    group: str
    fold: int
    role: str
    identity: tuple
    widths: tuple
    ending: str
    target: str

    @property
    def detail(self):
        return (*self.widths, self.ending)

    @property
    def width(self):
        return self.widths[1:]


def make_site(src, locus, identity, left, right, role):
    a, b = len(left), len(right)
    if min(a, b) < 2:
        return None
    return Site(src[locus]["group"], src[locus]["fold"], role, identity,
                (a, b), left[-2:], right[:2])


def sites(src, links, audit):
    found = []
    for a, b in links:
        row = make_site(src, b, (a, b), src[a]["tokens"][-1],
                        src[b]["tokens"][0], "PHYSICAL")
        if row is not None:
            found.append(row)
    for l, row in sorted(src.items()):
        words = row["tokens"]
        adjacent = ((i, words[i-1], words[i]) for i in range(2, len(words)-1)) if audit else (
            (i, a, b) for i, (a, b) in enumerate(pairwise(words[1:-1]), start=2))
        for i, a, b in adjacent:
            event = make_site(src, l, (l, i), a, b, "INTERNAL")
            if event is not None:
                found.append(event)
    assert len({x.identity for x in found}) == len(found)
    return found


class PairLaw:
    def __init__(self, rows, alphabet, audit):
        self.audit = audit
        size = len(alphabet)**2
        self.uniform = Fraction(1, size) if audit else 1/size
        self.counts = defaultdict(Counter)
        self.total = Counter()
        if audit:
            # Construct a flat histogram, then independently rebuild each row.
            events = Counter((key, x.target) for x in rows for key in (
                ("GAP", ()), ("GAP", x.width), ("GAP", x.widths), ("GAP", x.detail),
                (x.role, x.width), (x.role, x.detail)))
            for (key, pair), n in events.items():
                self.counts[key][pair] = n
                self.total[key] += n
        else:
            for x in rows:
                self.add("GAP", ((), x.width, x.widths, x.detail), x.target)
                self.add(x.role, (x.width, x.detail), x.target)
        assert self.total["GAP", ()] == len(rows)

    def add(self, role, keys, target):
        for ctx in keys:
            key = role, ctx
            self.counts[key][target] += 1
            self.total[key] += 1

    def posterior(self, role, keys, target, probability):
        for ctx in keys:
            key = role, ctx
            n = self.total[key]
            if n:
                hit = self.counts[key][target]
                if self.audit:
                    probability = Fraction(hit, n+PRIOR) + Fraction(PRIOR, n+PRIOR)*probability
                else:
                    probability = (hit + PRIOR*probability)/(n+PRIOR)
        return probability

    def predict(self, query):
        p = self.posterior("GAP", ((), query.width, query.widths, query.detail),
                           query.target, self.uniform)
        result = {"GAP": p}
        for role in ROLES:
            result[role] = self.posterior(role, (query.width, query.detail), query.target, p)
        return result


def support(rows):
    fold_ids = sorted({x.fold for x in rows})
    out = {}
    for fold in fold_ids:
        fit = [x for x in rows if x.fold != fold and x.role == "INTERNAL"]
        hold = [x for x in rows if x.fold == fold and x.role == "PHYSICAL"]
        widths = Counter(x.widths for x in fit)
        endings = Counter(x.ending for x in fit)
        details = Counter(x.detail for x in fit)
        common = [x for x in hold if min(widths[x.widths], endings[x.ending]) >= 5]
        out[str(fold)] = dict(physical=len(hold), internal_fit=len(fit),
            matched=len(common), groups=sorted({x.group for x in common}),
            exact_context=sum(details[x.detail] > 0 for x in hold))
    supported = sum(x["matched"] for x in out.values())
    groups = {g for x in out.values() for g in x["groups"]}
    return dict(by_fold=out, matched=supported, groups=len(groups),
                passes=supported >= 100 and len(groups) >= 25)


def contrasts(by_group, role, seed, audit):
    out = {}
    other = next(r for r in ROLES if r != role)
    for i, opponent in enumerate(("GAP", other)):
        values = {}
        for g, rows in by_group.items():
            d = [x["scores"][role]-x["scores"][opponent] for x in rows]
            values[g] = fsum(d)/len(d)
        bounds = context.partition.effects.effect(values, seed+i, audit)[0]
        mean, result, interval = bounds["mean"], bounds["deletion"], bounds["range"]
        out[role+"-"+opponent] = bounds | dict(
            positive=min(mean, result[0]) > MARGIN and interval[0] > 0,
            negative=max(mean, result[1]) < -MARGIN and interval[1] < 0,
            equivalent=max(map(abs, (mean, *result, *interval))) < MARGIN)
    return out


def evaluate(raw, links, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    views, by_view = {}, {}
    for view, src in entries.items():
        assert all(set("".join(x["tokens"])) <= set(ALPHABET) for x in src.values())
        pairs = context.link_rows(src, links[view], owned, view)
        rows = sites(src, pairs, audit)
        check = support(rows)
        counts = Counter(x.role for x in rows)
        views[view] = dict(support=check, sites=dict(counts), links=len(pairs),
                          link_sha=sha256(encode(pairs)).hexdigest())
        by_view[view] = rows
        checkpoint(dict(view=view, stage="COMMON_SUPPORT", sites=dict(counts), support=check))
    prefix = "PHYSICAL_WORD_ONSET_"
    if not all(v["support"]["passes"] for v in views.values()):
        return dict(outcome=prefix+"UNASSESSABLE", views=views, source_policy_counts=policy)
    co_primary = []
    for vi, (view, rows) in enumerate(by_view.items()):
        ledgers = {role: defaultdict(list) for role in ROLES}
        fold_records = {}
        for fold in sorted({x.fold for x in rows}):
            budget()
            train = [x for x in rows if x.fold != fold]
            held = [x for x in rows if x.fold == fold]
            assert not ({x.group for x in train} & {x.group for x in held})
            model = PairLaw(train, ALPHABET, audit)
            for x in held:
                probs = model.predict(x)
                scores = {k: log2(v) for k, v in probs.items()}
                ledgers[x.role][x.group].append(dict(identity=x.identity, widths=x.widths,
                    context_sha=sha256(encode([x.ending, x.target])).hexdigest(), scores=scores))
            fold_records[str(fold)] = dict(train=dict(Counter(x.role for x in train)),
                                          held=dict(Counter(x.role for x in held)))
            checkpoint(dict(view=view, stage="HELD_GAPS", fold=fold, **fold_records[str(fold)]))
        effects = {r: contrasts(ledgers[r], r, 1931000+100*vi+10*i, audit)
                   for i, r in enumerate(ROLES)}
        views[view].update(ledger=ledgers, fits=fold_records, comparison=effects)
        co_primary.extend(effects["PHYSICAL"].values())
    outcome = "PHYSICAL_GAIN" if all(x["positive"] for x in co_primary) else (
        "EQUIVALENT" if all(x["equivalent"] for x in co_primary) else "OPEN")
    return dict(outcome=prefix+outcome, views=views, source_policy_counts=policy)


def qualify():
    rows = [Site("a", 0, role, (role, i), (3,3), "aa", pair)
            for role, pair in zip(ROLES, ("ab", "ba"), strict=True) for i in range(30)]
    for detail in ((3,3,"aa"), (8,3,"bb"), (8,8,"bb")):
        w, v, p = detail
        queries = [Site("b", 1, "PHYSICAL", (i,), (w,v), p, "".join(s))
                   for i, s in enumerate(product("ab", repeat=2))]
        laws = [PairLaw(rows, "ab", audit) for audit in (False, True)]
        approximate, exact = [[law.predict(x) for x in queries] for law in laws]
        for k in MODELS:
            assert sum(x[k] for x in exact) == 1
            assert max(abs(x[k]-y[k]) for x,y in zip(approximate,exact,strict=True)) < 1e-12
        if v == 3:
            assert exact[1]["PHYSICAL"] > exact[1]["GAP"] > exact[1]["INTERNAL"]
            assert exact[2]["INTERNAL"] > exact[2]["GAP"] > exact[2]["PHYSICAL"]
        else:
            assert len(set(exact[0].values())) == 1
    share = rows + [Site(x.group, x.fold, x.role, (x.identity,), x.widths, x.ending,
                         "ba" if x.target == "ab" else "ab") for x in rows]
    matched = PairLaw(share, "ab", True).predict(queries[0])
    assert matched["PHYSICAL"] == matched["INTERNAL"]
    sample = {"f1r.1": dict(tokens=["aa","bb","a","ab","ba","aa"],group="f1",fold=0),
              "f1r.2": dict(tokens=["ab","bb","ba"],group="f1",fold=0)}
    checks = [(x.identity,x.role) for x in sites(sample,[("f1r.1","f1r.2")],False)]
    assert checks == [(("f1r.1","f1r.2"),"PHYSICAL"),(("f1r.1",4),"INTERNAL")]
    assert sites(sample,[("f1r.1","f1r.2")],False) == sites(sample,[("f1r.1","f1r.2")],True)


def fixture():
    alphabet = ALPHABET
    code = {g: "123456789abcdefghijklmnopq"[i] for i, g in enumerate(alphabet)}
    for row, split, folds in context.adjacent_fixture():
        words = ["aaa", "baa", "abb", "baa", "aaa"]
        units = [["A"+code[c] for c in w] for w in words]
        spans = [[dict(start=i, end=i+1, code=c, rule_line=1) for i,c in enumerate(u)]
                 for u in units]
        yield row | dict(tokens=words, units=units, spans=spans), split, folds


def run_once(sources,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=300:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal, (
             ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            names = ('E008_TRAIN_DERIVED',*LINKS)
            inputs = []
            for i,(name,(path,digest)) in enumerate(zip(names,sources.items(),strict=True)):
                budget()
                journal.write(encode(dict(path=path,sha256=digest,role=name)))
                journal.flush()
                consumed.append(path)
                inputs.append(markers.edits.read_archive(path,digest,True) if i==0 else context.metadata(path,digest))
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            result = evaluate(inputs[0],dict(zip(LINKS,inputs[1:],strict=True)),split,folds,
                              audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        native = out+'/invented.jsonl.gz'
        geometry = {view:{} for view in LINKS}
        with gzip.open(ROOT/native,'xb') as stream:
            for row,split,folds in fixture():
                stream.write(encode(row))
                if row['view'].endswith('|strict-v1'):
                    geometry[row['source']+'_EVA'][row['locus_id']] = row['folio_group']
        sources = {native:base.sha(native)}
        for view,lines in geometry.items():
            synthetic = []
            for loc,g in lines.items():
                p,n = loc.rsplit('.',1)
                next_id = p+'.'+str(int(n)+1)
                synthetic.append(dict(locus=loc,group=g,page=p,next_locus=next_id,eligible=next_id in lines))
            path = out+'/invented_'+view+'.json.gz'
            with gzip.open(ROOT/path,'xb') as stream:
                stream.write(encode(synthetic))
            sources[path] = base.sha(path)
        for audit in (False,True):
            receipt = run_once(sources,split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert result['outcome']=='PHYSICAL_WORD_ONSET_PHYSICAL_GAIN'
        assert all(v['support']['passes'] for v in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['exact pair normalization and fallback','width and role eligibility','known physical onset contrast',
                'two full-size invented phases']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and reg['source_order']==list(SOURCE)
    assert not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(SOURCE,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
