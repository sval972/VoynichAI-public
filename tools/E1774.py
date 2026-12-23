"""Calibrate focused-anchor third-word forecasts on paired historical writing."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1694 as control, E1772 as forecast

base, page, edits, aligned, encode = forecast.base, forecast.page, forecast.edits, forecast.aligned, forecast.encode
matched, aligned_scope, bound = forecast.matched, forecast.aligned_scope, forecast.bound
previous, relaxed = forecast.previous, forecast.relaxed
historical = control.historical
SOURCE = forecast.uniform.learned.SOURCE | historical.SOURCE
OUT = 'results/E1774'
REG = 'data/metadata/E1774_registration.json'
PROTOCOL = 'experiments/E1774_HISTORICAL_THIRD_WORD_CONTROL_PROTOCOL.md'
CODE = 'tools/E1774.py'
NATIVE = tuple(edits.VIEWS)
FORMS = tuple(control.FORMS)
MODES = forecast.MODES
PAGE_CAP = 64
PAIR_MARGIN = F(5,1000)
SCALE = 10**12


def native_positions(raw, split, folds, audit, budget, owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return None,dict(source_policy=policy,alignment=lineage)
    _,identities = aligned_scope.match_slots(rows,lineage)
    index = [{(r['locus'],r['i']):r for r in rows[v]} for v in NATIVE]
    data = []
    for identity in identities:
        l = identity['locus']
        indices = identity['indices']
        pair = [x[l,i] for x,i in zip(index,indices,strict=True)]
        a,b = pair
        assert a['word']==b['word'] and a['page']==b['page'] and a['group']==b['group'] and a['fold']==b['fold']
        if all(5<=len(r['word'])<=12 for r in pair):
            data.append(dict(id=[l,indices],locus=l,page=a['page'],group=a['group'],fold=a['fold'],
                             words=[r['word'] for r in pair]))
    return data,dict(source_policy=policy,alignment_lines=lineage['lines'],agreed_roles=len(identities),paired_length=len(data))


def paired_history(raw, audit, budget, owned):
    rows,lineage = history_rows(raw,audit,budget,owned)
    data = []
    for a,b in zip(*(rows[v] for v in FORMS),strict=True):
        assert all(a[k]==b[k] for k in ('id','page','locus','group','fold'))
        data.append({k:a[k] for k in ('id','page','locus','group','fold')} | dict(words=[a['word'],b['word']]))
    return data,lineage


def training_counts(data):
    counts = {i:(Counter(),Counter()) for i in range(5)}
    for r in data:
        for i,w in enumerate(r['words']):
            counts[r['fold']][i][w] += 1
    return counts


def fit(counts, exclusions):
    laws,power = [],[]
    for i in range(2):
        c = Counter()
        for j,views in counts.items():
            if j not in exclusions:
                c.update(views[i])
        total = c.total()+len(c)
        if not total:
            return None
        laws.append({w:(n+1)/total for w,n in sorted(c.items())})
        power.append(F(sum((n+1)**2 for n in c.values()),total**2))
    return laws,power


def frame(data, laws, fold, audit, budget):
    pages,identity = defaultdict(list),{}
    for r in data:
        if r['fold']==fold and all(w in p for w,p in zip(r['words'],laws,strict=True)):
            pages[r['page']].append(r)
            assert identity.setdefault(r['page'],r['group'])==r['group']
    out = (defaultdict(dict),defaultdict(dict))
    selected,discarded = [],0
    for p,rows in sorted(pages.items()):
        budget()
        key = lambda r:(sha256(encode(['E1774',p,r['id']])).digest(),str(r['id']))
        if audit:
            ranked = sorted((key(r),i) for i,r in enumerate(rows))
            chosen = [rows[i] for _,i in ranked[:PAGE_CAP]]
        else:
            chosen = sorted(rows,key=key)[:PAGE_CAP]
        assert len({str(r['id']) for r in chosen})==len(chosen)
        selected.extend((p,r['id']) for r in chosen)
        discarded += len(rows)-len(chosen)
        for j,g in enumerate(out):
            lines = defaultdict(Counter)
            for r in chosen:
                lines[r['locus']][r['words'][j]] += 1
            if len(lines)>=3:
                g[identity[p]][p] = [lines[k] for k in sorted(lines)]
    return out,dict(selected=len(selected),discarded=discarded,selected_sha=sha256(encode(selected)).hexdigest())


def geometry(groups, p2, audit):
    result = {}
    for g,pages in sorted(groups.items()):
        n,h,m = 0,0,0
        for rows in pages.values():
            pairs,hit,t,_ = previous.count_lines(rows,audit)
            assert pairs>0 and t>0
            n += pairs
            h += hit
            m += relaxed.geometry([r.total() for r in rows])[0]
        result[g] = dict(pairs=n,hits=h,observed=F(h,n),base=p2,capacity=F(m,n)*(1-p2))
    return result


def strength(tables):
    counts = [[len(r),sum(x['pairs'] for x in r.values()),sum(x['hits'] for x in r.values())] for r in tables]
    qualified = all(g>=20 and n>=10000 and h>=100 for g,n,h in counts)
    theta = F(0)
    if qualified:
        a = sum(sum(x['observed']-x['base'] for x in r.values())/len(r) for r in tables)
        b = sum(sum(x['capacity'] for x in r.values())/len(r) for r in tables)
        theta = min(F(1,2),max(F(0),a/b)) if b else F(0)
    return F(round(theta*SCALE),SCALE),dict(qualified=qualified,counts=counts)


def check_rates(values, margin):
    n = len(values)
    if n<2:
        return dict(passes=False)
    total = fsum(values)
    deletions = [(total-v)/(n-1) for v in values]
    point = total/n
    return dict(passes=max(abs(x) for x in (point,*deletions))<=margin,
                gap=point,deletions=[min(deletions),max(deletions)])


def summarize(rows, pair, seed, audit):
    groups = {}
    for g,cells in sorted(rows.items()):
        n,h = [sum(r[k] for r in cells) for k in ('contexts','matches')]
        groups[g] = dict(contexts=n,matches=h,
            score=[fsum(r['score'][j] for r in cells) for j in range(len(MODES))],
            expected=[fsum(r['predicted'][j] for r in cells)/n for j in range(len(MODES))],
            active=any(F(r['rate'])>0 for r in cells))
    n,h,active = [sum(r[k] for r in groups.values()) for k in ('contexts','matches','active')]
    support = active>=20 and n>=1000 and h>=25
    pair_errors = [float(r['gap']) for r in pair.values()]
    out = dict(support=support,contexts=n,matches=h,active_groups=active,groups=len(groups),
               pair_calibration=check_rates(pair_errors,float(PAIR_MARGIN)),group_table=groups,
               pair_table={g:{k:str(x) for k,x in r.items()} for g,r in pair.items()})
    if not support:
        return out
    boot = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for j in (0,1,3):
        scores = [dict(group=g,glyphs=r['contexts'],gain_bits=r['score'][j]-r['score'][2]) for g,r in groups.items()]
        contrasts[MODES[j]+'-FOCUSED'] = boot(scores,seed)['summary']
    rate = [r['matches']/r['contexts']-r['expected'][2] for r in groups.values()]
    return out | dict(focused_rate=check_rates(rate,forecast.RATE_MARGIN),contrasts=contrasts,
                      observed=fsum(r['matches']/r['contexts'] for r in groups.values())/len(groups))


def corpus(data, labels, seed, audit, budget, checkpoint):
    counts = training_counts(data)
    states,scores,held = {},({},{}),({},{})
    for outer in range(5):
        tables = ({},{})
        for inner in range(5):
            if inner==outer:
                continue
            model = fit(counts,{outer,inner})
            if model is None:
                continue
            laws,power = model
            cohorts,_ = frame(data,laws,inner,audit,budget)
            for i,g in enumerate(cohorts):
                q = geometry(g,power[i],audit)
                assert not tables[i].keys() & q.keys()
                tables[i].update(q)
        theta,fit_info = strength(tables)
        states[str(outer)] = fit_info | dict(theta=str(theta))
        model = fit(counts,{outer})
        if model is None:
            continue
        laws,power = model
        cohorts,selection = frame(data,laws,outer,audit,budget)
        for i,g in enumerate(cohorts):
            pair = geometry(g,power[i],audit)
            assert not held[i].keys() & pair.keys()
            held[i].update({group:r | dict(gap=r['observed']-r['base']-theta*r['capacity']) for group,r in pair.items()})
            for group,pages in g.items():
                q = [forecast.cell_score(lines,laws[i],theta,audit) for lines in pages.values()]
                q = [r for r in q if r is not None]
                if q:
                    assert group not in scores[i]
                    scores[i][group] = q
        states[str(outer)]['selection'] = selection
        checkpoint(dict(corpus=labels[0],fold=outer,theta=str(theta),qualified=fit_info['qualified']))
    views = {v:summarize(scores[i],held[i],seed+i,audit) for i,v in enumerate(labels)}
    qualified = sum(r['qualified'] for r in states.values())>=4
    return views,states,qualified


def failure(views):
    rates = all(max(v['focused_rate']['gap'],*v['focused_rate']['deletions'])<-forecast.RATE_MARGIN for v in views)
    winner = any(all(v['contrasts'][m+'-FOCUSED']['mean']>forecast.SCORE_MARGIN and
                     v['contrasts'][m+'-FOCUSED']['low']>1e-10 for v in views) for m in ('COPY','DIFFUSE'))
    return rates and winner


def evaluate(native_raw, historical_raw, split, folds, audit, budget, checkpoint, owned):
    native_data,native_lineage = native_positions(native_raw,split,folds,audit,budget,owned)
    if native_data is None:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),views={},lineage=native_lineage)
    hist_data,hist_lineage = paired_history(historical_raw,audit,budget,owned)
    native,ns,nq = corpus(native_data,NATIVE,1774000,audit,budget,checkpoint)
    hist,hs,hq = corpus(hist_data,FORMS,1774100,audit,budget,checkpoint)
    views = native | hist
    if not (nq and hq and all(v['support'] for v in views.values())):
        outcome = 'UNASSESSABLE_SUPPORT'
    elif not all(v['pair_calibration']['passes'] for v in views.values()):
        outcome = 'UNASSESSABLE_PAIR_CALIBRATION'
    elif failure(list(native.values())) and failure(list(hist.values())):
        outcome = 'SHARED_FOCUSED_FAILURE'
    elif failure(list(native.values())) and all(v['focused_rate']['passes'] for v in hist.values()):
        outcome = 'LIMITED_HISTORICAL_CONTRAST'
    else:
        outcome = 'UNRESOLVED'
    return dict(outcome=outcome,decision=dict(status=outcome),views=views,training=dict(native=ns,historical=hs),
                native_lineage=native_lineage,historical_lineage=hist_lineage)


def qualify():
    forecast.qualify()
    data = [dict(id=str(j),locus=str(j//5),page='P',group='G',fold=0,words=['aaaaa','bbbbb']) for j in range(80)]
    count = training_counts(data)
    laws,p2 = fit(count,set())
    assert p2==[F(1),F(1)] and laws==[{'aaaaa':1.},{'bbbbb':1.}]
    a=frame(data,laws,0,False,lambda:None)
    b=frame(data,laws,0,True,lambda:None)
    assert a==b and a[1]['selected']==PAGE_CAP and a[1]['discarded']==16
    assert not frame(data,laws,1,False,lambda:None)[1]['selected']
    assert fit(count,{0}) is None
    table = {str(j):dict(pairs=600,hits=9,observed=F(3,200),base=F(1,100),capacity=F(1,50)) for j in range(20)}
    assert strength([table,table])[0]==F(1,4)
    assert strength([table,{}])[0]==0


def history_rows(raw,audit,budget,owned):
    rows = {f:[] for f in FORMS}
    statuses,seen_lines,seen_records = Counter(),set(),set()
    page_status,dispositions = defaultdict(Counter),defaultdict(sha256)
    previous = -1
    for i,line in enumerate(raw.splitlines()):
        if i%128==0:
            budget()
        r = json.loads(line)
        rid,start,p,locus = (r[k] for k in ('record_id','byte_start','page_event_path','line_event_path'))
        assert rid not in seen_records and start>previous
        seen_records.add(rid)
        previous = start
        first = bool(p and locus and (p,locus) not in seen_lines)
        if p and locus:
            seen_lines.add((p,locus))
        dispositions[p].update(line+b'\n')
        status = r['status']
        statuses[status] += 1
        page_status[p][status] += 1
        if status=='excluded':
            assert r['reason']
            continue
        assert status=='accepted' and p and locus
        kind,chunks,spans = (r[k] for k in ('class','outside_chunks','spans'))
        assert len(chunks)==len(spans)+1 and (kind=='marked_changed')==bool(spans)==(r['facs']!=r['dipl'])
        assert kind in ('marked_changed','unchanged')
        statuses[kind] += 1
        page_status[p][kind] += 1
        words = {}
        for f in FORMS:
            replacement = [x[f]['text'] for x in spans]
            assert all(replacement)
            word,_ = historical.spans(chunks,replacement,audit)
            assert word==r[f] and word and all(not 0xD800<=ord(c)<=0xDFFF for c in word)
            words[f] = word
        if first or any(not 5<=len(w)<=12 for w in words.values()):
            page_status[p]['first_omitted' if first else 'length_omitted'] += 1
            continue
        page_status[p]['paired_fit'] += 1
        for f,w in words.items():
            rows[f].append(dict(id=rid,page=p,group=p,fold=control.history_fold(p),locus=locus,word=w))
    if not owned:
        assert dict(statuses)==dict(accepted=59158,excluded=4068,marked_changed=21275,unchanged=37883)
        assert sum(c['accepted']>0 for c in page_status.values())==123
    assert [r['id'] for r in rows['facs']]==[r['id'] for r in rows['dipl']]
    return rows,dict(statuses=dict(statuses),pages=[
        [p,dispositions[p].hexdigest(),dict(page_status[p])] for p in sorted(dispositions,key=str)])



def fixture_history():
    for j,r in enumerate(control.fixture_history()):
        if r['status']=='excluded':
            yield r
            continue
        p = j%123
        code = p%6
        prefix = 'aaaa' + 'abcdef'[code] + 'abcdef'[(j//123)%6]
        if r['class']=='marked_changed':
            yield r | dict(facs=prefix+'ꝛ',dipl=prefix+'ee',outside_chunks=[prefix,''])
        else:
            yield r | dict(facs=prefix+'é',dipl=prefix+'é',outside_chunks=[prefix+'é'])


def run_once(native_source,historical_source,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress, (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            def log_pass(source,role):
                path,digest = source
                budget()
                assert path not in consumed
                journal.write(encode(dict(path=path,sha256=digest,role=role)))
                journal.flush()
                consumed.append(path)
            log_pass(native_source,'DERIVED_TRAIN')
            native_raw = edits.read_archive(*native_source,True)
            log_pass(historical_source,'DERIVED_PAIRED_HISTORICAL')
            historical_raw = historical.historical.read(*historical_source)
            result = evaluate(native_raw,historical_raw,split,folds,audit,budget,checkpoint,owned)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    p,q = out+'/invented_train.jsonl.gz',out+'/invented_historical.jsonl.gz'
    with gzip.open(ROOT/p,'xb') as f:
        for row,split,folds in bound.fixture():
            f.write(encode(row))
    with gzip.open(ROOT/q,'xb') as f:
        for row in fixture_history():
            f.write(encode(row))
    for audit in (False,True):
        receipt = run_once((p,base.sha(p)),(q,base.sha(q)),split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert r['historical_lineage']['statuses']['accepted']==59158
    assert set(r['views'])==set(NATIVE+FORMS)
    assert all(v['contexts']>0 for v in r['views'].values())
    assert all(len(states)==5 for states in r['training'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['literal paired extraction and first-word refusal','exact held and nested pair calibration',
                'paired hash cap and source-fold routing','full invented dual-corpus conditional audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys() & reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    native_source = next((k,v) for k,v in SOURCE.items() if k not in historical.SOURCE)
    historical_source = next(iter(historical.SOURCE.items()))
    print(json.dumps(run_once(native_source,historical_source,split,folds,OUT,audit,freeze)))




if __name__=='__main__':
    main()
