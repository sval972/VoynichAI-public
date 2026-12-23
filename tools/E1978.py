"""Test noninitial hidden width against a recorded-Currier matched donor law."""

from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

from tools import E1976 as prior
from tools import E1723 as annotation

complete,projection=prior.complete,prior.projection
base,page,encode,markers=prior.base,prior.page,prior.encode,prior.markers
full,half,parity=prior.full,prior.half,prior.parity
VIEWS=prior.VIEWS
FRAME=annotation.META
SOURCE=prior.SOURCE | {FRAME:annotation.SOURCE[FRAME]}
OUT="results/E1978"
REG="data/metadata/E1978_registration.json"
PROTOCOL="experiments/E1978_CURRIER_MATCHED_WIDTH_PROTOCOL.md"
CODE="tools/E1978.py"
MODES=("BROAD","CURRIER","SAME_PAGE")


def score_part(target,donor,fit,peers,audit):
    d=defaultdict(Counter)
    for r in donor:
        if r.word in fit.familiar:
            w,j=r.cell[:2]
            d[j][w]+=1
    laws={}
    combos=[[] for _ in MODES]
    active=0
    unmatched=0
    for r in target:
        if r.word not in fit.familiar:
            continue
        w,j=r.cell[:2]
        if j not in laws:
            broad,local=fit.width_laws(j,d[j],audit)
            n=d[j].total()
            p=peers.get(j)
            if n and not p:
                laws[j]=(broad,broad,broad),True
            else:
                currier=full.blend(fit.priors[j][0],p,n,audit)
                laws[j]=(broad,currier,local),False
            assert all(sum(row.values())==1 for row in laws[j][0])
        predicted,missing=laws[j]
        unmatched+=missing
        active+=predicted[1]!=predicted[2]
        for acc,p in zip(combos,predicted,strict=True):
            acc.append(log2(p[w]))
    return dict(slots=len(target),informative=active,missing_role=unmatched,
           scored=len(combos[0]),scores=[round(fsum(k),8) for k in combos],
           donor_counts={str(j):d[j].total() for j in sorted(d)})


def evaluate_page(rows,fit,peers,label,audit):
    frame=parity.divide(rows,audit)
    stock=sha256(encode([[r.line,r.index,r.head,r.tail,r.cell] for r in rows])).hexdigest()
    data=dict(original_slots=len(rows),original_stock_sha=stock,label=label)
    if label not in annotation.LABELS:
        return data | dict(status="UNCLASSIFIED")
    if not frame:
        return data | dict(status="INSUFFICIENT_PARITY_LINES")
    return data | dict(status="SCORED",parts=[score_part(z,frame[1-i],fit,peers,audit)
                                                for i,z in enumerate(frame)])


def compare(flat,seed,audit):
    out={}
    for j,(a,b) in enumerate(((2,1),(2,0),(1,0))):
        effects={g:fsum(p["scores"][a]-p["scores"][b] for p in parts)/n
                 for g,parts in flat.items() if (n:=sum(p["scored"] for p in parts))}
        out[MODES[a]+"_OVER_"+MODES[b]]=complete.pairing.interval(effects,seed+j,audit,.02)
    return out


def evaluate(raw,meta,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for v in VIEWS:
        labels,join=annotation.annotate(v,entries[v],meta)
        groups=defaultdict(lambda:defaultdict(list))
        fold_of={}
        for locus,r in sorted(entries[v].items()):
            g,f=r["group"],r["fold"]
            assert fold_of.setdefault(g,f)==f and g in labels
            words=r["tokens"]
            slots=list(half.span(locus,words))[1:] if audit else list(projection.tail_slots(locus,words[1:]))
            groups[g][r["page"]].extend(slots)
        shape=(len(entries[v]),sum(len(r) for b in groups.values() for r in b.values()))
        if not owned:
            assert shape==projection.EXPECTED["TRAIN"][v]
        ledger={}
        fits={}
        for f in sorted(set(fold_of.values())):
            train={g:[r for seq in paths.values() for r in seq] for g,paths in groups.items() if fold_of[g]!=f}
            fit=complete.WidthFit([r for seq in train.values() for r in seq])
            by_label={l:defaultdict(Counter) for l in annotation.LABELS}
            used=defaultdict(list)
            for g,rows in sorted(train.items()):
                label=labels[g]
                if label in annotation.LABELS:
                    used[label].append(g)
                    for r in rows:
                        w,j=r.cell[:2]
                        by_label[label][j][w]+=1
            fits[f]={l:dict(groups=list(used[l]),roles={j:p.total() for j,p in sorted(by_label[l].items())})
                     for l in annotation.LABELS}
            for g,b in sorted(groups.items()):
                if fold_of[g]!=f:
                    continue
                budget()
                group_label=labels[g]
                assert g not in used[group_label]
                pool=by_label.get(group_label,{})
                ledger[g]={p:evaluate_page(rows,fit,pool,group_label,audit) for p,rows in b.items()}
                checkpoint(dict(view=v,group=g,stage="CURRIER_MATCHED_WIDTH_GROUP",pages=len(b),label=group_label))
        flat={g:full.all_parts(x) for g,x in ledger.items()}
        affected={g:sum(r["informative"] for r in rows) for g,rows in flat.items()}
        n,g=sum(affected.values()),sum(x>0 for x in affected.values())
        views[v]=dict(ledger=ledger,recorded_groups=dict(Counter(labels.values())),
                joins_sha256=join,source_shape=shape,fitting_peer_counts=fits,
                support=dict(slots=n,groups=g,passes=n>=200 and g>=25))
    prefix="CURRIER_MATCHED_WIDTH_"
    result=dict(views=views,source_policy_counts=policy,protected_results_used=False)
    if not all(a["support"]["passes"] for a in views.values()):
        return result | dict(outcome=prefix+"UNASSESSABLE")
    for i,v in enumerate(VIEWS):
        r=views[v]
        r["comparison"]=compare({g:full.all_parts(x) for g,x in r["ledger"].items()},
                                1978000+100*i,audit)
    scores=[a["comparison"] for a in views.values()]
    local=all(p["SAME_PAGE_OVER_CURRIER"]["positive"] and p["SAME_PAGE_OVER_BROAD"]["positive"] for p in scores)
    explained=all(p["CURRIER_OVER_BROAD"]["positive"] and p["SAME_PAGE_OVER_CURRIER"]["equivalent"] for p in scores)
    return result | dict(outcome=prefix+("LOCAL_BEYOND_CURRIER" if local else "CURRIER_ACCOUNTED" if explained else "OPEN"))


def qualify():
    prior.qualify()
    rows=[r for n,words in enumerate((("a","aaa","aaaa"),("a","aaa","aaa"),("a","bbaa","bbaa")))
          for r in half.span("owned.0"+str(n),words)]
    fit=complete.WidthFit(rows)
    tests=[score_part(rows,rows,fit,{j:Counter({1:1,3:2,4:3}) for j in range(3)},audit)
           for audit in (False,True)]
    assert tests[0]==tests[1]
    assert tests[0]["informative"]>0 and tests[0]["missing_role"]==0


def fixture():
    yield from prior.fixture()


def run_once(sources, split, folds, out, audit, freeze, owned=False):
    phase = 'auditor' if audit else 'producer'
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f'{out}/{phase}_started.json', dict(freeze=freeze, owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        assert peak < 512*1024**2 and time.monotonic()-start < 180
    try:
        (text_path, digest), (meta_path, meta_digest) = list(sources.items())
        base.write(f'{out}/{phase}_metadata_journal.json', dict(path=meta_path, sha256=meta_digest))
        consumed.append(meta_path)
        frame_bytes = (ROOT/meta_path).read_bytes()
        assert len(frame_bytes) < 8*1024**2 and sha256(frame_bytes).hexdigest() == meta_digest
        frame = json.loads(frame_bytes)
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 4*1024**2
            base.write(f'{out}/{phase}_source_journal.json', dict(path=text_path, sha256=digest))
            consumed.append(text_path)
            result = evaluate(markers.edits.read_archive(text_path, digest, True), frame, split, folds, audit, budget, checkpoint, owned)
        budget()
        assert len(encode(result))<4*1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic()-start, peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json', dict(freeze=freeze, error_type=type(error).__name__,
                   error=str(error), consumed=consumed, remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json', dict(native_payload_reads=0))
    qualify()
    path, meta = out+'/invented.jsonl.gz', out+'/invented_annotation.json'
    joins, teachers, classification = [], defaultdict(dict), {}
    with gzip.open(ROOT/path, 'xb') as f:
        for row, split, folds in fixture():
            f.write(encode(row))
            if not row['view'].endswith('|strict-v1'):
                continue
            source, group, locus = (row[k] for k in ('source', 'folio_group', 'locus_id'))
            if group not in teachers[source]:
                i = len(teachers[source])
                label = None if i == 0 else annotation.LABELS[(i//5)%2]
                teachers[source][group] = label
                classification[source+':'+group] = dict(source=source, group=group, teacher=label, records=1,
                    L_codes=[label] if label else [], L_states={'known': 1} if label else {'unknown': 1},
                    reason='ALL_KNOWN_SAME' if label else 'UNKNOWN_OR_MIXED')
            joins.append(dict(view=source+'_EVA', source_index=len(joins), locus=locus, page=locus.rsplit('.',1)[0],
                              group=group, fold=row['fold']))
    base.write(meta, dict(passes=True, joins=joins, teachers=dict(teachers), classification=classification))
    sources = {p: base.sha(p) for p in (path, meta)}
    for audit in (False, True):
        receipt = run_once(sources, split, folds, out, audit, '0'*40, True)
    assert receipt['status'] == 'AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(z['support']['passes'] and z['recorded_groups']['UNCLASSIFIED'] for z in r['views'].values())
    assert r['outcome']=='CURRIER_MATCHED_WIDTH_LOCAL_BEYOND_CURRIER'
    base.write(out+'/qualification.json', dict(status='PASS', native_payload_reads=0, complete=receipt,
        checks=['exact Currier annotation joins','equal donor weights and noninitial roles',
                'planted local width advantage with recorded category fixed','both full invented phases']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source'] == SOURCE and not (SOURCE.keys() & reg['bindings'].keys())
    assert all(base.sha(p) == h for p, h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status'] == 'PASS'
    assert len(freeze) == 40 and subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip() == freeze
    for path in (REG, PROTOCOL, CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'], cwd=ROOT)).hexdigest() == base.sha(path)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS")
        return
    split, folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(SOURCE, split, folds, OUT, audit, freeze)))


if __name__ == '__main__':
    main()
