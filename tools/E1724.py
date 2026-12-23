"""Compare first-doubling and later-continuation cohort effects."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from math import fsum, log2
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1723 as cohort

width, whole, familiar, base = cohort.width, cohort.whole, cohort.familiar, cohort.base
page, edits, aligned, encode = cohort.page, cohort.edits, cohort.aligned, cohort.encode
SOURCE = cohort.SOURCE
OUT = 'results/E1724'
REG = 'data/metadata/E1724_registration.json'
PROTOCOL = 'experiments/E1724_EARLY_VS_LATE_CLOCK_PROTOCOL.md'
CODE = 'tools/E1724.py'
MODES = ('COMMON', 'EARLY', 'LATE', 'FULL')
CONTRASTS = ((1,0), (2,0), (3,0), (1,2), (2,1), (3,1), (3,2))


def parameters(params, label):
    r,u = params['COMMON']
    v,w = params.get(label, (r,u))
    return (r,u), (v,u), (r,w), (v,w)


def fitted(rows, cap, audit, budget):
    eta, nested = whole.fit_eta(rows, audit, budget)
    specs = {r:width.swap.initialize(s) for r,s in whole.word_model(rows,audit,True).items()}
    stock = sorted({r['word']:r['kind'] for r in rows}.items())
    names = [w for w,_ in stock]
    pi = familiar.calibration(rows,specs,eta,audit,budget)
    params, hist = cohort.clocks(rows,audit)
    choices = {l:parameters(params,l) for l in (*cohort.LABELS,'UNCLASSIFIED')}
    configs = {}
    for theta in sorted({q for modes in choices.values() for q in modes}):
        cells = {r:familiar.fit_cells(s,theta,stock,audit) for r,s in specs.items()}
        # Retain the exact class-1 joint measure and suppress class 0.
        joint = {r:width.width_law(s,theta,names,cells[r] | {0:cells[r][0] | {'class_mass':0.}},pi[r],cap,audit)[1]
                 for r,s in specs.items()}
        configs[theta] = dict(base=specs,clock=theta,cells=cells,calibration=pi,stock=set(names),joint=joint)
    return dict(eta=eta,choices=choices,configs=configs), dict(eta=eta,nested=nested,params=params,
                 histogram={l:{str(k):p for k,p in h.items()} for l,h in hist.items()},choices=choices)


def bootstrap(strata, seed, audit):
    groups = [[q for _,q in sorted(s.items())] for s in strata.values() if s]
    all_groups = [q for s in groups for q in s]
    n = len(all_groups)
    if not n:
        return {}
    rng = Random(seed)
    draws = [[s[rng.randrange(len(s))] for s in groups for _ in s] for _ in range(2000)]
    total = sum(q[0] for q in all_groups)
    add = fsum if audit else sum
    result = {}
    for i,(m,b) in enumerate(CONTRASTS):
        ref = sorted(add(q[1][i] for q in draw)/n for draw in draws)
        result[MODES[m]+'-'+MODES[b]] = dict(mean=fsum(q[1][i] for q in all_groups)/n,
            pooled=fsum(q[0]*q[1][i] for q in all_groups)/total,low=ref[50],high=ref[1949])
    return result


def score(rows, fits, seed, audit, budget):
    words, joint, history = defaultdict(Counter), defaultdict(Counter), Counter()
    full, conditional, ledger = defaultdict(list), defaultdict(list), []
    for i,row in enumerate(rows):
        if i%200==0:
            budget()
        p,role,w,label = (row[k] for k in ('page','role','word','label'))
        f = fits[row['fold']]
        theta = f['choices'][label]
        eta = f['eta'] if history[p] else 0.
        cp = eta*words[p][w]/history[p] if history[p] else 0.
        cw = eta*joint[p][len(w)]/history[p] if history[p] else 0.
        typed = bool(row['kind'])
        prob, cond = [], []
        for k in theta:
            config = f['configs'][k]
            raw,_ = familiar.probabilities(config,row,audit)
            x = (1-eta)*raw[3]+cp
            prob.append(log2(x))
            if typed:
                y = (1-eta)*config['joint'][role][len(w)]+cw
                assert 0 < x <= y+1e-12
                cond.append(log2(x/y))
        scores = [prob[m]-prob[b] for m,b in CONTRASTS]
        diagnostic = [cond[m]-cond[b] for m,b in CONTRASTS] if typed else None
        key = label,row['group']
        full[key].append(scores)
        if typed:
            conditional[key].append(diagnostic)
            joint[p][len(w)] += 1
        words[p][w] += 1
        history[p] += 1
        ledger.append(dict(locus=row['locus'],index=row['i'],group=row['group'],label=label,word_sha=edits.word_hash(w),
                           exact_width=len(w),conditional=diagnostic,complete=scores))
    panels = {}
    for j,(name,tables) in enumerate((('COMPLETE',full),('CONDITIONAL',conditional))):
        summaries = defaultdict(dict)
        for (l,g),rs in sorted(tables.items()):
            summaries[l][g] = len(rs), [fsum(c)/len(rs) for c in zip(*rs,strict=True)]
        sets = {'KNOWN':{l:summaries[l] for l in cohort.LABELS}} | {l:{l:summaries[l]} for l in (*cohort.LABELS,'UNCLASSIFIED')}
        panels[name] = {k:bootstrap(s,seed+10*j+i,audit) for i,(k,s) in enumerate(sets.items())}
    return panels,ledger


def decide(views):
    if not all(z['support']['passes'] for z in views.values()):
        return dict(status='UNASSESSABLE', full_gap_small=False)
    data = [z['forecasts']['CONDITIONAL']['KNOWN'] for z in views.values()]
    for m,b in (('EARLY','LATE'),('LATE','EARLY')):
        if all(q[k]['mean']>.025 and q[k]['low']>1e-10 for q in data for k in (m+'-COMMON',m+'-'+b)):
            small = all(-.025 < q['FULL-'+m]['low'] <= q['FULL-'+m]['high'] < .025 for q in data)
            return dict(status=m+'_ADVANTAGE',full_gap_small=small)
    return dict(status='UNRESOLVED',full_gap_small=False)


def evaluate(raw, frame, split, folds, audit, budget, checkpoint, owned):
    entries, policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(v,recs) in enumerate(entries.items()):
        labels,digest = cohort.annotate(v,recs,frame)
        rows = [r | {'label':labels[r['group']]} for r in whole.project(recs,audit,budget)]
        support = cohort.support(rows)
        out = dict(support=support,annotation=labels,line_join_sha=digest)
        if support['passes']:
            cap = max(len(r['word']) for r in rows)
            fits,training = {},{}
            for f in sorted({r['fold'] for r in rows}):
                budget()
                build = [r for r in rows if r['fold']!=f]
                assert not ({r['group'] for r in build} & {r['group'] for r in rows if r['fold']==f})
                fits[f],training[str(f)] = fitted(build,cap,audit,budget)
            forecasts,ledger = score(rows,fits,1724000+100*i,audit,budget)
            out.update(forecasts=forecasts,ledger=ledger,training=training)
        views[v] = out
        checkpoint(dict(view=v,words=len(rows),support=support['passes']))
    result = decide(views)
    return dict(outcome=result['status'],decision=result,views=views,source_policy_counts=policy)


def qualify():
    cohort.qualify()
    p = {'COMMON':(.7,.06),'A':(.8,.02),'B':(.6,.10)}
    assert parameters(p,'A') == ((.7,.06),(.8,.06),(.7,.02),(.8,.02))
    assert parameters(p,'UNCLASSIFIED') == ((.7,.06),)*4
    rows = [dict(word=w,role='SECOND',group=str(i)) for i,w in enumerate(('aib','aiib','ab','z'))]
    spec = width.swap.initialize(whole.word_model(rows,False,True)['SECOND'])
    stock = sorted((r['word'],whole.typed(r['word'])) for r in rows)
    pi = {0:{'unseen':.15},1:{'unseen':.55}}
    for theta in parameters(p,'A'):
        cells = familiar.fit_cells(spec,theta,stock,False)
        masked = cells | {0:cells[0] | {'class_mass':0.}}
        fit = dict(base={'SECOND':spec},clock=theta,cells={'SECOND':cells},stock={w for w,_ in stock},
                   calibration={'SECOND':pi})
        for audit in (False,True):
            j = width.width_law(spec,theta,fit['stock'],masked,pi,4,audit)[1]
            for n in (3,4):
                values = []
                other = whole.ALPHABET.replace('i','')
                for run in range(1,n-1):
                    for chars in product(other,repeat=n-run):
                        for k in range(1,n-run):
                            w = ''.join(chars[:k])+'i'*run+''.join(chars[k:])
                            row = dict(word=w,role='SECOND',kind=whole.typed(w,audit))
                            values.append(familiar.probabilities(fit,row,audit)[0][3])
                assert abs(fsum(values)-j[n]) < 1e-12


def run_once(sources,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak < 512*1024**2 and time.monotonic()-start < 120
    try:
        (path,digest),(meta,meta_digest) = list(sources.items())
        base.write(f'{out}/{phase}_metadata_journal.json',dict(path=meta,sha256=meta_digest))
        consumed.append(meta)
        frame = (ROOT/meta).read_bytes()
        assert len(frame) < 8*1024**2 and sha256(frame).hexdigest() == meta_digest
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(edits.read_archive(path,digest,True),json.loads(frame),split,folds,audit,budget,checkpoint,owned)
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
    path,meta = out+'/invented.jsonl.gz',out+'/invented_annotation.json'
    joins,teachers,classification = [],defaultdict(dict),{}
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in whole.fixture():
            f.write(encode(row))
            if not row['view'].endswith('|strict-v1'):
                continue
            source,g,locus = (row[k] for k in ('source','folio_group','locus_id'))
            if g not in teachers[source]:
                i = len(teachers[source])
                label = None if i%23 == 0 else cohort.LABELS[i%2]
                teachers[source][g] = label
                classification[source+':'+g] = dict(source=source,group=g,teacher=label,records=1,
                    L_codes=[label] if label else [],L_states={'known':1} if label else {'unknown':1},
                    reason='ALL_KNOWN_SAME' if label else 'UNKNOWN_OR_MIXED')
            joins.append(dict(view=source+'_EVA',source_index=len(joins),locus=locus,page=locus.rsplit('.',1)[0],
                              group=g,fold=row['fold']))
    base.write(meta,dict(passes=True,joins=joins,teachers=dict(teachers),classification=classification))
    sources = {p:base.sha(p) for p in (path,meta)}
    for audit in (False,True):
        receipt = run_once(sources,split,folds,out,audit,'0'*40,True)
    assert receipt['status'] == 'AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(z['support']['passes'] and z['forecasts']['CONDITIONAL']['UNCLASSIFIED'] for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
               checks=['exact class and width mass by enumeration','transition parameter swaps',
                       'no annotation-dependent unknown choice','full two-source invented replay']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source'] == SOURCE and all(base.sha(p) == h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status'] == 'PASS'
    assert len(freeze) == 40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip() == freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest() == base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(SOURCE,split,folds,OUT,audit,freeze)))


if __name__ == '__main__':
    main()
