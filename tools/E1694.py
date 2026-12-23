"""Calibrate the page-start novelty floor on paired known historical writing."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import permutations
from math import prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1629 as historical, E1693 as fresh

base,edits,encode,model = fresh.base,fresh.edits,fresh.encode,fresh.prior.model
SOURCE = fresh.SOURCE|historical.SOURCE
OUT = 'results/E1694'
REG = 'data/metadata/E1694_registration.json'
PROTOCOL = 'experiments/E1694_HISTORICAL_NOVELTY_CONTROL_PROTOCOL.md'
CODE = 'tools/E1694.py'
NATIVE = tuple(edits.VIEWS)
FORMS = historical.FORMS
VIEWS = (*NATIVE,*FORMS)
SCALARS = 0x110000-0x800


def history_fold(page):
    return int.from_bytes(sha256(encode(['E1694','Wormianus',page])).digest(),'big')%5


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
            rows[f].append(dict(id=rid,page=p,group=p,fold=history_fold(p),role='BODY',word=w))
    if not owned:
        assert dict(statuses)==dict(accepted=59158,excluded=4068,marked_changed=21275,unchanged=37883)
        assert sum(c['accepted']>0 for c in page_status.values())==123
    assert [r['id'] for r in rows['facs']]==[r['id'] for r in rows['dipl']]
    return rows,dict(statuses=dict(statuses),pages=[
        [p,dispositions[p].hexdigest(),dict(page_status[p])] for p in sorted(dispositions,key=str)])


def position_prob(c,counts,alphabet):
    denom = 2*counts.total()+len(alphabet)+1
    if c in alphabet:
        return Fraction(2*counts[c]+1,denom)
    return Fraction(1,denom*(SCALARS-len(alphabet)))


def baseline(w,tables,alphabet,audit):
    shape = model.shape(w)
    values = []
    for i in range(1,len(w)-1):
        char = w[i]
        pos = tables.get(('POSITION','BODY',len(w),i),Counter())
        p = position_prob(char,pos,alphabet)
        for k in (('EDGES','BODY',shape,i),('CHAIN','BODY',shape,i,w[max(0,i-2):i])):
            counts = tables.get(k,Counter())
            n = counts.total()
            if audit and n:
                p = Fraction(n,n+8)*Fraction(counts[char],n)+Fraction(8,n+8)*p
            else:
                p = (counts[char]+8*p)/(n+8)
        values.append(p)
    return prod(values)


def splice_mass(words,audit):
    n = len(words)
    assert n>=2
    width = len(next(iter(words)))
    hits = 0
    for cut in range(2,width-1):
        if audit:
            left,right = defaultdict(set),defaultdict(set)
            for w in words:
                left[w[:cut]].add(w)
                right[w[cut:]].add(w)
            hits += sum(len(left[w[:cut]])*len(right[w[cut:]])-len(left[w[:cut]]&right[w[cut:]]) for w in words)
        else:
            left = Counter(w[:cut] for w in words)
            right = Counter(w[cut:] for w in words)
            hits += sum(left[w[:cut]]*right[w[cut:]]-1 for w in words)
    return Fraction(hits,n*(n-1)*(width-3))


def prepare(rows,budget):
    fitted,receipts = {},{}
    for f in sorted({r['fold'] for r in rows}):
        budget()
        train = [r for r in rows if r['fold']!=f]
        forms = {r['word'] for r in train}
        alphabet = {c for w in forms for c in w}
        bins = defaultdict(set)
        for w in forms:
            bins[model.shape(w)].add(w)
        stocks = {k:v for k,v in bins.items() if len(v)>=2}
        fitted[f] = stocks,alphabet
        receipts[str(f)] = dict(groups=sorted({r['group'] for r in train}),occurrences=len(train),
            forms=len(forms),alphabet=sorted(alphabet),
            stock_hash=sha256(encode([[list(k),sorted(edits.word_hash(w) for w in v)] for k,v in sorted(stocks.items())])).hexdigest())
    return fitted,receipts


def membership_mass(stock,tables,alphabet,audit,budget):
    values = []
    for w in sorted(stock):
        budget()
        values.append(baseline(w,tables,alphabet,audit))
    b = fresh.bound.floor.setup.owned_source.total(values,audit)
    q = 1-(7*b+float(splice_mass(stock,audit)))/8
    assert 0<q<1
    return q


def allowed(row,fit):
    return model.shape(row['word']) in fit[row['fold']][0]


def view(rows,training,fits,audit,index,budget):
    forecasts,shapes = {},{}
    groups = defaultdict(list)
    for f,(stocks,alphabet) in fits.items():
        requested = {model.shape(r['word']) for r in rows if r['fold']==f}
        if requested:
            tables = model.fit([r for r in training if r['fold']!=f])
            for shape in sorted(requested):
                q = membership_mass(stocks[shape],tables,alphabet,audit,budget)
                forecasts[f,*shape] = [q]*3
            del tables
    slots = {key:i for i,key in enumerate(sorted(forecasts))}
    places,hashes,ledger = {},{},[]
    for r in rows:
        budget()
        w,g,p,f = (r[k] for k in ('word','group','page','fold'))
        s = model.shape(w)
        key = f,*s
        shapes[g,p,key] = ['BODY']
        y = w not in fits[f][0][s]
        groups[g].append(y)
        place = places.setdefault((g,p),len(places))
        spelling = hashes.setdefault(edits.word_hash(w),len(hashes))
        ledger.append([r['id'],place,slots[key],spelling,y])
    support = dict(words=len(rows),groups=len(groups),seeds=len(shapes),novel=sum(x[-1] for x in ledger))
    out = dict(support=support,rows=ledger,places=list(places),spelling_hashes=list(hashes),
               fields=['id','place_index','forecast_index','spelling_index','novel'],
               q=[[list(k),forecasts[k][0]] for k in slots])
    if support['words']>=1000 and support['groups']>=20 and support['seeds']>=300:
        out['floor'] = fresh.floor_summary(groups,shapes,forecasts,False,audit,1694000+index,budget)
    return out


def evaluate(native_raw,historical_raw,split,folds,audit,budget,checkpoint,owned=False):
    entries,policy = edits.parse_records(native_raw,split,folds,audit,budget,owned)
    rows,source = history_rows(historical_raw,audit,budget,owned)
    native_receipts = {}
    for v in NATIVE:
        rr,ids,coverage = fresh.prior.previous.project(entries[v],budget)
        rows[v] = [r | dict(role='BODY',id=f"{r['locus']}:{r['position']}") for r in rr]
        native_receipts[v] = dict(lines=ids,coverage=coverage)
    fits,receipts,admitted,views = {},{},{},{}
    for v in VIEWS:
        fits[v],receipts[v] = prepare(rows[v],budget)
        admitted[v] = [r for r in rows[v] if allowed(r,fits[v])]
    common = set(r['id'] for r in admitted['facs'])&set(r['id'] for r in admitted['dipl'])
    for v in FORMS:
        admitted[v] = [r for r in admitted[v] if r['id'] in common]
    assert [r['id'] for r in admitted['facs']]==[r['id'] for r in admitted['dipl']]
    for i,v in enumerate(VIEWS):
        views[v] = view(admitted[v],rows[v],fits[v],audit,i,budget)
        checkpoint(dict(view=v,support=views[v]['support']))
    result = dict(views=views,fit_receipts=receipts,native_receipts=native_receipts,
        historical_lineage=source,source_policy_counts=policy,common_history=len(common))
    if any('floor' not in v for v in views.values()):
        return result | dict(outcome='UNASSESSABLE_HISTORICAL_NOVELTY')
    s = {v:d['floor']['status'] for v,d in views.items()}
    native_violation = all(s[v]=='VIOLATION' for v in NATIVE)
    if native_violation and any(s[v]=='VIOLATION' for v in FORMS):
        outcome = 'SHARED_NOVELTY_MODEL_FAILURE'
    elif native_violation and all(s[v]=='ESCAPE' for v in FORMS):
        outcome = 'LIMITED_HISTORICAL_NOVELTY_CONTRAST'
    else:
        outcome = 'UNRESOLVED_HISTORICAL_NOVELTY'
    aa,bb = [views[f]['floor']['details'] for f in FORMS]
    assert [r['group'] for r in aa]==[r['group'] for r in bb]
    assert [r['count'] for r in aa]==[r['count'] for r in bb]
    differences = [dict(group=a['group'],glyphs=1,gain_bits=b['gain_bits']-a['gain_bits'])
                   for a,b in zip(aa,bb,strict=True)]
    boot = base.reference_bootstrap if audit else base.bootstrap
    return result | dict(outcome=outcome,decisions=s,paired_history=boot(differences,1694004))


def qualify():
    assert len(fresh.bound.floor.setup.layout_metadata())==2
    counts = Counter({'a':2,'é':1})
    alphabet = set(counts)
    assert sum(position_prob(c,counts,alphabet) for c in alphabet)+(SCALARS-len(alphabet))*position_prob('ꝛ',counts,alphabet)==1
    stock = {'aaéad','aoéad','aéoad'}
    pairs = list(permutations(stock,2))
    draws = [a[:i]+b[i:] for a,b in pairs for i in range(2,4)]
    for audit in (False,True):
        assert splice_mass(stock,audit)==Fraction(sum(w in stock for w in draws),len(draws))
    raw = historical.fixture()
    a,_ = history_rows(raw,False,lambda:None,True)
    b,_ = history_rows(raw,True,lambda:None,True)
    assert a==b and all(not rs for rs in a.values())


def fixture_history():
    abc = 'abcéꝛ'
    for i in range(63226):
        p = i%123
        locus = (i//123)//13
        identity = dict(record_id=f'owned{i}',byte_start=3*i,page_event_path=f'p{p}',line_event_path=f'p{p}.l{locus}')
        if i>=59158:
            yield identity | dict(status='excluded',reason='invented boundary')
            continue
        code = (i//123)%1024
        stem = ''.join(abc[(code//5**j)%5] for j in range(4))
        a,z = abc[(code//32)%5],abc[(code//128)%5]
        t = 'ꝛ' if i<21275 else 'é'
        word = a+stem+t+z
        if i<21275:
            yield identity | dict(status='accepted',**{'class':'marked_changed'},facs=word,dipl=a+stem+'ee'+z,
                outside_chunks=[a+stem,z],spans=[dict(facs=dict(text=t),dipl=dict(text='ee'))])
        else:
            yield identity | dict(status='accepted',**{'class':'unchanged'},facs=word,dipl=word,outside_chunks=[word],spans=[])


def run_once(native_source,historical_source,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,fresh.bound.floor.setup.page.working_set())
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
        return fresh.bound.floor.setup.page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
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
        for row,split,folds in fresh.bound.floor.setup.owned_source.fixture():
            f.write(encode(row))
    with gzip.open(ROOT/q,'xb') as f:
        for row in fixture_history():
            f.write(encode(row))
    for audit in (False,True):
        receipt = run_once((p,base.sha(p)),(q,base.sha(q)),split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert r['historical_lineage']['statuses']['accepted']==59158
    assert all('floor' in v for v in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['normalized Unicode bucket','exact historical splice mass','literal paired reconstruction',
                'common historical positions','native metadata loader','63,226 invented historical records',
                'full-size invented manuscript frame and audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    if sys.argv[1:]==['--preflight']:
        qualify()
        print('LAYOUT_AND_FORMULAS_PASS')
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = fresh.bound.floor.setup.layout_metadata()
    native_source = next(iter(fresh.SOURCE.items()))
    historical_source = next(iter(historical.SOURCE.items()))
    print(json.dumps(run_once(native_source,historical_source,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
