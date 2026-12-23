"""Test optional width allography on the fixed paired historical archive."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1709 as old

base,page,encode = old.base,old.page,old.encode
history,control = old.historical,old.control
SOURCE = old.SOURCE
OUT = 'results/E1728'
REG = 'data/metadata/E1728_registration.json'
PROTOCOL = 'experiments/E1728_OPTIONAL_WIDTH_ALLOGRAPH_PROTOCOL.md'
CODE = 'tools/E1728.py'
SYMBOLS = ('l','n')
MODES = ('WORD','LINE')


def project(raw,audit,budget,owned):
    events = {v:{c:[] for c in SYMBOLS} for v in history.FORMS}
    statuses, pages, lines, ids = Counter(),set(),set(),set()
    exclusions, pending = [],[]
    previous, current = -1,None
    lineage = sha256()
    def flush():
        for i,(rid,texts) in enumerate(pending):
            if not i or texts is None:
                continue
            for v,w in texts.items():
                runs = defaultdict(list)
                for c,a,b in history.groups_of(w,audit):
                    if c in SYMBOLS:
                        runs[c].append((a,b))
                for c,r in runs.items():
                    if len(r)==1 and r[0][0]>0 and r[0][1]<len(w):
                        a,b = r[0]
                        events[v][c].append((rid,current[0],current,(w[:a],w[b:]),i==len(pending)-1,b-a))
    for i,line in enumerate(raw.splitlines()):
        if i%500==0:
            budget()
        r = json.loads(line)
        rid,start,p,l = (r[k] for k in ('record_id','byte_start','page_event_path','line_event_path'))
        assert rid not in ids and start>previous
        previous = start
        ids.add(rid)
        statuses[r['status']] += 1
        texts = None
        if r['status']=='accepted':
            assert p and l
            pages.add(p)
            cls, marks, chunks = r['class'],r['spans'],r['outside_chunks']
            assert cls in ('unchanged','marked_changed') and (cls=='marked_changed')==bool(marks)
            assert len(chunks)==len(marks)+1 and bool(marks)==(r['facs']!=r['dipl'])
            statuses[cls] += 1
            texts = {v:history.spans(chunks,[m[v]['text'] for m in marks],audit)[0] for v in history.FORMS}
            assert all(w and w==r[v] for v,w in texts.items())
            lineage.update(encode([rid,start,p,l,cls,texts]))
        else:
            assert r['status']=='excluded' and r['reason']
            exclusions.append([rid,start,p,l,r['reason']])
        if p and l:
            key = (p,l)
            if key!=current:
                flush()
                assert key not in lines
                lines.add(key)
                current,pending = key,[]
            pending.append((rid,texts))
    flush()
    assert owned or (dict(statuses)=={'accepted':59158,'excluded':4068,'unchanged':37883,'marked_changed':21275}
                     and len(pages)==123)
    return events,dict(statuses=dict(statuses),pages=len(pages),lines=len(lines),exclusions=exclusions,
                       accepted_lineage=lineage.hexdigest())


def conflict(table,audit):
    used = [(key,h) for key,h in table.items() if h.total()>1]
    n = sum(h.total() for _,h in used)
    paid = sum(min(h.total()-h[k] for k in h) if audit else h.total()-max(h.values()) for _,h in used)
    return dict(repeated=n,paid=paid,events=len({k[0] for k,_ in used}),floor=str(Fraction(paid,n)) if n else None)


def measure(rows,multipliers,audit):
    pages,lines,codes = (defaultdict(Counter) for _ in range(3))
    widths = []
    for (rid,p,l,scaffold,last,r),m in zip(rows,multipliers,strict=True):
        w = r*m
        widths.append(w)
        pages[p,(scaffold,last)][w] += 1
        lines[l,(scaffold,last)][w] += 1
        codes[scaffold,w][r] += 1
    output = control.signature(pages,audit)
    for k in ('group_counts','repeat_counts'):
        output.pop(k)
    line = conflict(lines,audit)
    line['supported'] = line['repeated']>=30 and line['events']>=8
    collisions = [h for h in codes.values() if len(h)>1]
    return dict(page=output,line=line,three_way=bool(output['joint'] and line['supported'] and Fraction(line['floor'])>=Fraction(3,20)),
                collisions=dict(forms=len(collisions),word_only_errors=sum(h.total()-max(h.values()) for h in collisions)),
                widths_sha=sha256(encode(widths)).hexdigest())


def exact_marginals(rows):
    pages = defaultdict(list)
    for _,p,_,_,_,r in rows:
        pages[p].append(r)
    values = {}
    for k in (2,3):
        means = [sum(Fraction(3*int(r>=k)+7*int(2*r>=k),10) for r in counts)/len(counts) for counts in pages.values()]
        values[k] = sum(means)/len(means)
    return dict(S2=str(values[2]),S3=str(values[3]),marginal_D=str(values[2]**2-values[3]))


def study(events,sign,index,audit,budget):
    by_view = {v:z[sign] for v,z in events.items()}
    support = {v:len(rs) for v,rs in by_view.items()}
    if min(support.values())==0:
        return dict(status='UNASSESSABLE_NO_RUNS',runs=support)
    literal = {v:measure(rs,[1]*len(rs),audit) for v,rs in by_view.items()}
    ids = {'WORD':sorted({r[0] for rs in by_view.values() for r in rs}),
           'LINE':sorted({r[2] for rs in by_view.values() for r in rs})}
    output = {}
    for mode,id_index in (('WORD',0),('LINE',2)):
        observed = {v:[] for v in by_view}
        for j in range(39):
            budget()
            rng = Random(1728000+10000*index+100*j+(mode=='LINE'))
            m = {identity:1+int(rng.randrange(10)<7) for identity in ids[mode]}
            for v,rs in by_view.items():
                z = measure(rs,[m[r[id_index]] for r in rs],audit)
                if mode=='LINE':
                    assert z['line']==literal[v]['line']
                observed[v].append(z)
        page_pass = {v:sum(z['page']['joint'] for z in ds) for v,ds in observed.items()}
        line_pass = {v:sum(z['three_way'] for z in ds) for v,ds in observed.items()}
        output[mode] = dict(draws=observed,page_joint_draws=page_pass,three_way_draws=line_pass,
                            page_pass=min(page_pass.values())>=32,three_way_pass=min(line_pass.values())>=32)
    return dict(status='MEASURED',literal=literal,exact_marginals={v:exact_marginals(rs) for v,rs in by_view.items()},encoders=output,
                source_event_counts=support,common_events=len({r[0] for r in by_view['facs']}&{r[0] for r in by_view['dipl']}),
                identity_sha={v:sha256(encode(rs)).hexdigest() for v,rs in by_view.items()})


def evaluate(raw,audit,budget,checkpoint,owned):
    source,lineage = project(raw,audit,budget,owned)
    out = {}
    for i,c in enumerate(SYMBOLS):
        out[c] = study(source,c,i,audit,budget)
        checkpoint(dict(symbol=c,status=out[c]['status']))
    decisions = {scope:[f'{c}/{mode}' for c,z in out.items() if z['status']=='MEASURED'
                        for mode,m in z['encoders'].items() if m[scope+'_pass']] for scope in ('page','three_way')}
    status = 'THREE_WAY_CAPACITY' if decisions['three_way'] else 'PAGE_CAPACITY_ONLY' if decisions['page'] else 'NO_JOINT_CAPACITY'
    if not any(z['status']=='MEASURED' and all(t['page']['supported'] for t in z['literal'].values()) for z in out.values()):
        status = 'UNASSESSABLE'
    return dict(outcome=status,decision=decisions,controls=out,lineage=lineage)


def qualify():
    rows = [(str(i),'p',('p','l'),('a','b'),False,n) for i,n in enumerate((1,1,2))]
    for audit in (False,True):
        literal = measure(rows,[1,1,1],audit)
        shared = measure(rows,[2,2,2],audit)
        varying = measure(rows,[2,1,1],audit)
        assert literal['line']==shared['line']
        assert literal['collisions']['forms']==0 and varying['collisions']=={'forms':1,'word_only_errors':1}
        pair = rows[:2]
        assert measure(pair,[1,2],audit)['line']['paid']==1
        assert measure(pair,[2,2],audit)['line']['paid']==0
        assert exact_marginals(pair)=={'S2':'7/10','S3':'0','marginal_D':'49/100'}


def fixture():
    for j,row in enumerate(old.fixture()):
        if row['status']!='accepted':
            yield row
            continue
        c = SYMBOLS[j%2]
        length = 2 if j%97==0 else 1
        w = 'a'+c*length+'b'+str((j//32)%11)
        yield row | dict(facs=w,dipl=w,outside_chunks=[w])


def run_once(path,digest,out,audit,freeze,owned=False):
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
            result = evaluate(history.historical.read(path,digest),audit,budget,checkpoint,owned)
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
        for row in fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert set(r['decision']['three_way'])=={'l/WORD','n/WORD'}
    assert all('LINE' not in key for key in r['decision']['three_way'])
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
               checks=['exact marginal widths','line floor invariance','real collisions','positive and decoy controls',
                       'full historical-size invented replay']))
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
    print(json.dumps(run_once(*next(iter(SOURCE.items())),OUT,audit,freeze)))


if __name__=='__main__':
    main()
