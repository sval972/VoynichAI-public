"""Re-evaluate the TRAIN stretch score after balancing exact spellings."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum
from pathlib import Path
from random import Random
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1658 as common

stretch, base = common.stretch, common.base
OUT = 'results/E1659'
REG = 'data/metadata/E1659_registration.json'
PROTOCOL = 'experiments/E1659_TYPE_BALANCED_STRETCH_PROTOCOL.md'
CODE = 'tools/E1659.py'
COHORTS = ('ALL', 'NOVEL')
VIEWS = ('ZL_EVA', 'IT_EVA')
SOURCES = {
    'producer': {'results/E1653/producer.json.gz':'d48c576e6e5e831d7070b9341b179a812794b4d3ae42ca7d211170baf1f41a1b'},
    'auditor': {'results/E1653/auditor_candidate.json.gz':'e9c5412459f77acefbeaadeb91ef564fc0db2efa83e8a67e1ab8c26d26afc4b4'},
}


def frame(view):
    words, scores = view['words'], view['ledger']
    for word, row in zip(words, scores, strict=True):
        assert all(word[k]==row[k] for k in ('group','locus','position'))
        bits = word['mask']
        assert all(b in (0,1) for b in bits)
        length, count, runs = len(bits), sum(bits), bits[0]+sum(a<b for a,b in zip(bits,bits[1:]))
        assert (length,count,runs)==tuple(word[k] for k in ('length','occupied','stretches'))
        assert common.eligible((length,count,runs))==word['informative']==(row['conditional_chain_minus_one'] is not None)
        assert len(word['word_sha256'])==64
    return words, scores


def fit_counts(words, fold, audit):
    cells, known = defaultdict(dict), set()
    off_fold = [word for word in words if word['fold']!=fold]
    for word in off_fold:
        form = word['word_sha256']
        known.add(form)
        cell = word['role'],word['length'],word['occupied']
        runs = word['stretches']
        assert cells[cell].setdefault(form,runs)==runs
    if audit:
        unique = {(word['role'],word['length'],word['occupied'],word['word_sha256'],word['stretches'])
                  for word in off_fold}
        counts = defaultdict(Counter)
        for role,length,count,_,runs in unique:
            counts[role,length,count][runs] += 1
        assert dict(counts)=={k:Counter(v.values()) for k,v in cells.items()}
        return counts,known
    return {k:Counter(v.values()) for k,v in cells.items()},known


def summarize(rows, seed, limits):
    groups = defaultdict(lambda:defaultdict(list))
    for row in rows:
        groups[row['group']][row['word_sha256']].append(row)
    support = dict(occurrences=len(rows), types=len({r['word_sha256'] for r in rows}),
                   groups=len(groups), type_groups=sum(map(len,groups.values())))
    support['passes'] = support['types']>=limits[0] and support['groups']>=limits[1]
    if not support['passes']:
        return dict(support=support)
    means = {}
    for group, types in sorted(groups.items()):
        new = fsum(fsum(r['type_fit'] for r in x)/len(x) for x in types.values())/len(types)
        old = fsum(fsum(r['occ_fit'] for r in x)/len(x) for x in types.values())/len(types)
        occ = [r['occ_fit'] for x in types.values() for r in x]
        means[group] = [new,old,new-old,fsum(occ)/len(occ)]
    rng = Random(seed)
    n = len(means)
    values = list(means.values())
    draws = []
    for _ in range(2000):
        sample = [values[rng.randrange(n)] for _ in range(n)]
        draws.append([fsum(row[j] for row in sample)/n for j in range(4)])
    intervals = []
    for j in range(4):
        s = sorted(row[j] for row in draws)
        intervals.append(dict(mean=fsum(row[j] for row in values)/n,low=s[49],high=s[1949]))
    names = ('type_fit','occurrence_fit_balanced','type_minus_occurrence','occurrence_fit_occurrence_weighted')
    return dict(support=support,intervals=dict(zip(names,intervals,strict=True)),means=means,draws=draws)


def evaluate(payload, audit, budget, checkpoint, limits=(25,10)):
    assert payload['outcome']=='STRETCH_TAIL_CHAIN' and set(payload['views'])==set(VIEWS)
    result = {}
    for index, name in enumerate(VIEWS):
        budget()
        words, original = frame(payload['views'][name])
        rows, fits = [], {}
        for fold in sorted({w['fold'] for w in words}):
            budget()
            cells, known = fit_counts(words,fold,audit)
            for word, old in zip(words,original,strict=True):
                if word['fold']!=fold or not word['informative']:
                    continue
                role,length,count,runs,form = (word[k] for k in ('role','length','occupied','stretches','word_sha256'))
                is_novel = form not in known
                assert old['novel']==is_novel
                key = fold,role,length,count
                if key not in fits:
                    hist = cells.get((role,length,count),Counter())
                    _,logs,p1,coefficient = stretch.fit_cell(length,count,hist,audit)
                    fits[key] = dict(hist=dict(hist),logs=logs,p1=p1,coefficient=coefficient)
                logs = fits[key]['logs']
                rows.append({k:word[k] for k in ('group','fold','word_sha256','locus','position')} |
                            dict(novel=is_novel,occ_fit=old['conditional_chain_minus_one'],
                                 type_fit=(logs['CHAIN'][runs]-logs['ONE'][runs])/stretch.LN2))
        cohorts = {c:summarize([r for r in rows if c=='ALL' or r['novel']],1659000+2*index+i,limits)
                   for i,c in enumerate(COHORTS)}
        result[name] = dict(cohorts=cohorts,fits=[[list(k),v] for k,v in sorted(fits.items())],rows=rows)
        checkpoint(dict(view=name,support={k:v['support'] for k,v in cohorts.items()}))
    def joint(cohort, statistic, direction):
        for view in result.values():
            value = view['cohorts'][cohort]
            if not value['support']['passes']:
                return False
            stat = value['intervals'][statistic]
            if direction==1 and (stat['mean']<=.05 or stat['low']<=1e-10):
                return False
            if direction==-1 and (stat['mean']>=-.05 or stat['high']>=-1e-10):
                return False
        return True
    transfer = joint('NOVEL','type_fit',1)
    attenuation = joint('ALL','type_minus_occurrence',-1)
    outcome = ('TRANSFER_AND_ATTENUATION' if transfer and attenuation else 'TRANSFER' if transfer
               else 'ATTENUATION' if attenuation else 'UNRESOLVED')
    return dict(views=result,outcome=outcome,transfer=transfer,attenuation=attenuation)


def run_once(path,digest,out,audit,freeze):
    phase = 'auditor' if audit else 'producer'
    started = time.monotonic()
    peak, consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,phase=phase))
    def budget():
        nonlocal peak
        peak = max(peak,stretch.working_set())
        assert peak<512*1024**2 and time.monotonic()-started<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(stretch.encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            raw = common.historical.historical.read(path,digest)
            payload = json.loads(raw)
            result = evaluate(payload,audit,budget,checkpoint)
        budget()
        return stretch.finalize(result,audit,freeze,out,consumed,time.monotonic()-started,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def fixture(n):
    words,scores = [],[]
    for i in range(n):
        fold = i%5
        bits = [1,0,1,1,0] if i%9 else [1,1,1,0,0]
        r = 2 if i%9 else 1
        recurring = i%3==0
        form = f'shared-{r}' if recurring else f'unique-{i//15}-{fold}-{r}'
        word = dict(group=f'g{i%55:02}',fold=fold,locus=f'invented-{i}',position=1,
                    role='BODY',length=5,occupied=3,stretches=r,mask=bits,
                    informative=r==2,word_sha256=sha256(form.encode()).hexdigest())
        words.append(word)
        scores.append({k:word[k] for k in ('group','locus','position')} |
                      dict(novel=not recurring,conditional_chain_minus_one=.07 if r==2 else None))
    return dict(words=words,ledger=scores)


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    path = out+'/invented.json.gz'
    payload = dict(outcome='STRETCH_TAIL_CHAIN',views=dict(zip(VIEWS,(fixture(5000),fixture(12676)),strict=True)))
    base.write(path,payload,True)
    digest = base.sha(path)
    a = fixture(240)['words']
    counts,known = fit_counts(a,0,False)
    assert (counts,known)==fit_counts(a,0,True) and sum(counts['BODY',5,3].values())<len(a)
    assert not summarize([],1,(25,10))['support']['passes']
    for audit in (False,True):
        receipt = run_once(path,digest,out,audit,'0'*40)
    assert receipt['status']=='AUDIT_PASS'
    p = base.readgz(out+'/producer.json.gz')
    assert all(c['support']['passes'] for v in p['views'].values() for c in v['cohorts'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['17,676 word rows','actual gzip','geometry','type collapse','novelty','support refusal',
                'paired group scoring','full candidate retention']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    print(json.dumps(run_once(*next(iter(SOURCES[phase].items())),OUT,audit,freeze)))


if __name__=='__main__':
    main()
