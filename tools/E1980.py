"""Attribute matched line dispersion to interior and terminal width assignments."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, permutations, product
from math import lcm
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1979 as prior

base, page, encode, markers = prior.base, prior.page, prior.encode, prior.markers
SOURCE, WITNESSES = prior.SOURCE, prior.VIEWS
OUT = "results/E1980"
REG = "data/metadata/E1980_registration.json"
PROTOCOL = "experiments/E1980_ORDINAL_WIDTH_DISPERSION_PROTOCOL.md"
CODE = "tools/E1980.py"
WIDTH_MAPS = ("EVA", "STA1")
ENDPOINTS = ("INTERIOR", "FINAL", "TOTAL")
DRAWS = 1999


def centered(values, audit):
    n = len(values)
    if audit:
        return F(sum((a-b)**2 for a, b in combinations(values, 2)), n)
    return sum(x*x for x in values) - F(sum(values)**2, n)


def dot(left, right):
    return sum(a*b for a, b in zip(left, right, strict=True))


def cross(body, final, audit):
    n = len(body)
    if audit:
        return F(2*sum((a-b)*(x-y) for (a,x),(b,y) in combinations(zip(body,final,strict=True), 2)), n)
    return 2*(dot(body, final)-F(sum(body)*sum(final), n))


class OrdinalStock:
    def __init__(self, rows, audit):
        self.n = len(rows)
        self.columns = tuple(zip(*rows, strict=True))
        self.body = tuple(sum(row[:-1]) for row in rows)
        self.final = self.columns[-1]
        self.interior_mobile = sum(min(col) != max(col) for col in self.columns[:-1])
        self.final_mobile = min(self.final) != max(self.final)
        self.expected = sum(centered(col, audit) for col in self.columns)
        self.raw_body = sum(t*t for t in self.body)
        self.raw_final = dot(self.body, self.final)
        sums = tuple(sum(r) for r in rows)
        total = centered(sums, audit)-self.expected
        interior = centered(self.body, audit)-sum(centered(c, audit) for c in self.columns[:-1])
        final = cross(self.body, self.final, audit)
        assert total == interior+final
        self.displacements = interior, final, total

    def eligible(self):
        if self.n < 2:
            return "SINGLETON"
        if self.interior_mobile < 2:
            return "INTERIOR_STOCK_INERT"
        if not self.final_mobile:
            return "FINAL_STOCK_INERT"
        return "MOBILE"

    def permuted_delta(self, rng, endpoint, audit):
        if endpoint == "FINAL":
            perm = shuffle(self.final, rng, audit)
            return 2*(dot(self.body, perm)-self.raw_final)
        columns = [shuffle(c, rng, audit) for c in self.columns[:-1]]
        if audit:
            squares = sum(sum(c[i] for c in columns)**2 for i in range(self.n))
        else:
            squares = sum(sum(row)**2 for row in zip(*columns, strict=True))
        return squares-self.raw_body


def shuffle(values, rng, audit):
    result = list(values)
    if audit:
        for i in reversed(range(1, len(result))):
            j = rng.randrange(0, i+1)
            result[i], result[j] = result[j], result[i]
    else:
        rng.shuffle(result)
    return result


def group_inputs(entries, audit):
    raw = defaultdict(lambda: defaultdict(list))
    for locus, row in sorted(entries.items()):
        eva = tuple(map(len, row["tokens"][1:]))
        sta = tuple(row["counts"][1:] if audit else map(len, row["units"][1:]))
        assert len(eva) == len(sta) and len(eva) >= 2 and all(sta)
        raw[row["group"]][(row["page"], len(eva)+1)].append((locus, eva, sta))
    group_data, all_lines, tail_slots = {}, 0, 0
    for group, strata in sorted(raw.items()):
        output = {}
        for (page_id, k), rows in sorted(strata.items()):
            locus, eva, sta = zip(*rows, strict=True)
            assemblies = [OrdinalStock(x, audit) for x in (eva, sta)]
            key = f"{page_id}/{k}"
            output[key] = (sha256(encode(locus)).hexdigest(), assemblies)
            all_lines += len(rows)
            tail_slots += len(rows)*(k-1)
        group_data[group] = output
    return group_data, [all_lines, tail_slots]


def conditional_rank(by_group, cumul, endpoint, seed, audit, budget, checkpoint, view, draws=DRAWS):
    inverses = {g: 1/value for g,value in cumul.items()}
    scale = lcm(*(x.denominator for x in inverses.values()))
    cells = [(int(scale*inverses[g]), s) for g in sorted(cumul) for s in by_group[g]]
    rng = Random(seed)
    lo = hi = ties = 0
    ledger = sha256()
    for i in range(1, draws+1):
        stat = sum(weight*s.permuted_delta(rng, endpoint, audit) for weight,s in cells)
        lo += stat <= 0
        hi += stat >= 0
        ties += stat == 0
        ledger.update(f"{stat}\n".encode())
        if i % 100 == 0 or i == draws:
            budget()
            checkpoint(dict(view=view, endpoint=endpoint, stage="RANK", draws=i, lower=lo, upper=hi))
    p = min(F(1), F(2*(1+min(lo,hi)), draws+1))
    return dict(p=float(p), rank=str(p), draws=draws, lower=lo, upper=hi, ties=ties,
                integer_weight_scale=str(scale), integer_sequence_sha256=ledger.hexdigest())


def assess(group_data, map_index, seed, audit, budget, checkpoint, view, draws=DRAWS):
    groups, ledger, sums = {}, {}, {}
    counts = Counter()
    support_lines = 0
    for group, strata in group_data.items():
        groups[group], ledger[group] = [], {}
        for key, (digest, variants) in strata.items():
            reasons = [a.eligible() for a in variants]
            here = variants[map_index]
            agreed = all(s=="MOBILE" for s in reasons)
            counts["/".join(reasons)] += 1
            ledger[group][key] = dict(loci_sha=digest, n=here.n, support_by_map=reasons, analyzed=agreed,
                                     expected=str(here.expected), parts=list(map(str,here.displacements)))
            if agreed:
                groups[group].append(here)
                support_lines += here.n
        if groups[group]:
            sums[group] = sum(s.expected for s in groups[group])
        budget()
        checkpoint(dict(view=view, group=group, stage="STRATA", strata=len(strata), mobile=len(groups[group])))
    support = dict(lines=support_lines, groups=len(sums), passes=support_lines>=100 and len(sums)>=25)
    result = dict(support=support, strata_status=dict(counts), ledger=ledger)
    if not support["passes"]:
        return result
    effects = {}
    for i,k in enumerate(ENDPOINTS):
        signed = {g: sum(s.displacements[i] for s in groups[g])/d for g,d in sums.items()}
        interval = prior.inference.interval({g:float(x) for g,x in signed.items()}, seed+i, audit, .10)
        interval.pop("passes")
        effects[k] = dict(group_estimates={g:str(x) for g,x in signed.items()}, interval=interval)
        if k != "TOTAL":
            effects[k]["null"] = conditional_rank(groups, sums, k, seed+10+i, audit, budget, checkpoint, view, draws)
    return result | dict(effects=effects)


def decide(views):
    if not all(x["support"]["passes"] for x in views.values()):
        return dict(outcome="UNASSESSABLE")
    def direction(key, name):
        passing = []
        for view in views.values():
            value = view["effects"][key]
            tested = value["interval"][name]
            if key != "TOTAL" and name != "equivalent":
                tested = tested and F(value["null"]["rank"]) <= F(1,20)
            passing.append(tested)
        return all(passing)
    flags = {k:{name:direction(k,name) for name in ("negative","positive","equivalent")} for k in ENDPOINTS}
    decision = "OPEN"
    if flags["TOTAL"]["negative"]:
        a,b = flags["INTERIOR"],flags["FINAL"]
        if a["negative"]:
            decision = "BOTH_COMPENSATE" if b["negative"] else "INTERIOR_COMPENSATES"
        elif a["equivalent"] and b["negative"]:
            decision = "FINAL_CONCENTRATED"
    return dict(outcome=decision, joint_flags=flags)


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    views, shapes = {}, {}
    for i, witness in enumerate(WITNESSES):
        groups, shape = group_inputs(entries[witness], audit)
        if not owned:
            assert tuple(shape) == tuple(prior.prior.projection.EXPECTED["TRAIN"][witness])
        shapes[witness] = shape
        for j, representation in enumerate(WIDTH_MAPS):
            label = witness.split("_")[0]+"_"+representation
            views[label] = assess(groups, j, 1980000+100*(2*i+j), audit, budget, checkpoint, label)
    return decide(views) | dict(views=views, source_shapes=shapes, source_policy_counts=policy, protected_access=False)


def qualify():
    rows = [(1,4,2),(1,6,3),(3,7,5)]
    for audit in (False, True):
        stock = OrdinalStock(rows, audit)
        mean_body = sum(centered(tuple(map(sum,zip(a,b,strict=True))), audit)
                        for a,b in product(*(permutations(col) for col in stock.columns[:-1])))/36
        mean_final = sum(cross(stock.body, f, audit) for f in permutations(stock.final))/6
        assert mean_body == sum(centered(c,audit) for c in stock.columns[:-1]) and mean_final == 0
    motifs = {"INTERIOR_COMPENSATES":[(9,1,3),(1,9,5)]*3,
              "FINAL_CONCENTRATED":[(1,1,17),(1,9,9),(9,1,9),(9,9,1)]*2}
    for expected, motif in motifs.items():
        trials = []
        for audit in (False, True):
            stock = OrdinalStock(motif,audit)
            singleton = OrdinalStock(motif[:1],audit)
            groups = {str(g):{"owned/4":("x",[stock,stock]),"owned/5":("y",[stock,singleton])}
                      for g in range(26)}
            trial = assess(groups, 0, 1980000, audit, lambda:None, lambda _:None, "owned", 199)
            assert trial["support"]["lines"]==26*len(motif)
            assert decide({"owned":trial})["outcome"]==expected
            trials.append(trial)
        assert trials[0]==trials[1]


def fixture():
    alphabet = prior.prior.parity.ALPHABET
    code = {g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(alphabet)}
    for row, split, folds in prior.prior.fixture():
        line = int(row["locus_id"].rsplit(".",1)[1])
        widths = (9,1,3) if line % 2 else (1,9,5)
        words = ["a"]+["e"*n for n in widths]
        units = [["A"+code[c] for c in w] for w in words]
        spans = [[dict(start=k,end=k+1,code=c,rule_line=1) for k,c in enumerate(v)] for v in units]
        yield row | dict(tokens=words, units=units, spans=spans),split,folds


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=300:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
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
    base.write(out+'/started.json', dict(source_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path, 'xb') as stream:
            for row, split, folds in fixture():
                stream.write(encode(row))
        for audit in (False, True):
            receipt = run_once(path, base.sha(path), split, folds, out, audit, '0'*40, True)
        assert receipt['status'] == 'AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert result["outcome"] == "INTERIOR_COMPENSATES"
    except BaseException as error:
        base.write(out+'/original_owned_failure.json', dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out+'/qualification.json', dict(status='PASS', source_payload_reads=0, complete=receipt,
        checks=['exhaustive column and final references', 'common mobility mask', 'planted interior and final cases',
                'exact null rank and centered integer archive', 'both complete invented phases']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS', json.dumps(dict(phase_started=False)))
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
