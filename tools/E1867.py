"""Apply frozen fusion forecasts to intact known historical endings."""
from collections import Counter, defaultdict
from hashlib import sha256
from io import BytesIO
from math import log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1847 as known, E1863 as width

historical = known.historical
base,page,encode = width.base,width.page,width.encode
SOURCE = historical.SOURCES
OUT = 'results/E1867'
REG = 'data/metadata/E1867_registration.json'
PROTOCOL = 'experiments/E1867_KNOWN_INTACT_FUSION_PROTOCOL.md'
CODE = 'tools/E1867.py'
FORMS = known.FORM_NAMES


def intact(rows,lineage,audit):
    blocked = {(r['page'],r['line']) for r in lineage['excluded']}
    keys = [(r['page'],r['line']) for r in rows]
    if audit:
        n = Counter(keys)
        admitted = [r for r,k in zip(rows,keys,strict=True) if k not in blocked and n[k]==1 and len(r['ids'])>=3]
    else:
        by_line = defaultdict(list)
        for r,k in zip(rows,keys,strict=True):
            by_line[k].append(r)
        admitted = [z[0] for k,z in by_line.items() if k not in blocked and len(z)==1 and len(z[0]['ids'])>=3]
    admitted.sort(key=lambda r:(r['page'],r['line']))
    ref,counts = known.historical_lines(rows,lineage)
    assert [(r['page'],r['fold'],tuple(r['forms'][f] for f in FORMS)) for r in admitted]==ref
    return admitted,counts


def prepare(lines,form):
    seen = defaultdict(set)
    rows = []
    for line in lines:
        words = line['forms'][form]
        f = line['fold']
        for w in words:
            seen[w].add(f)
        for j,w in enumerate(words[1:],1):
            rows.append(dict(group=line['page'],locus=(line['page'],line['line']),fold=f,i=j,word=w,
                             role=2 if j==len(words)-1 else 1))
    for r in rows:
        r['novel'] = seen[r['word']]=={r['fold']}
    return rows


def score_form(lines,form,seed,audit,budget,checkpoint):
    rows = prepare(lines,form)
    groups,training = defaultdict(list),{}
    for held in sorted({r['fold'] for r in rows}):
        budget()
        train = [r for r in rows if r['fold']!=held]
        test = [r for r in rows if r['fold']==held and r['role']==2]
        assert not ({r['group'] for r in train}&{r['group'] for r in test})
        weights,receipt,support = width.tune(train,audit,budget)
        law = width.WidthLaw(train,audit)
        for r in test:
            joint,length,parts,widths = law.probabilities(r['word'],2)
            def scores(b,z):
                return [log2(b),*(log2(width.fused.mix(b,p,t)) for p,t in zip(z,weights,strict=True))]
            groups[r['group']].append((r,scores(joint,parts),scores(length,widths)))
        training[str(held)] = dict(weights=weights,receipt=receipt,query=len(test),train=len(train),support=law.support and support)
        checkpoint(dict(form=form,fold=held,query=len(test),train=len(train),weights=weights,support=law.support and support))
    novel_pages = sum(any(r['novel'] for r,_,_ in z) for z in groups.values())
    novel_finals = sum(r['novel'] for z in groups.values() for r,_,_ in z)
    support = novel_pages>=25 and novel_finals>=70 and all(t['support'] and t['train']>=1000 for t in training.values())
    forecast = width.score(groups,seed,audit) if novel_pages>=2 else None
    return dict(novel_pages=novel_pages,novel_finals=novel_finals,training=training,
                finals=len(lines),pages=len(groups),support=support,forecast=forecast)


def decide(views):
    if not all(v['support'] for v in views.values()):
        return dict(status='UNASSESSABLE',positive=False,bounded_small=False)
    z = [v['forecast']['NOVEL_FINAL']['contrasts']['CONDITIONAL_FUSE_BASE'] for v in views.values()]
    positive = all(min(x['mean'],*x['deletion'])>.05 and x['range'][0]>0 for x in z)
    bounded = all(max(x['mean'],*x['deletion'],x['range'][1])<.15 for x in z)
    return dict(status='POSITIVE' if positive else 'BOUNDED_SMALL' if bounded else 'OPEN',positive=positive,bounded_small=bounded)


def evaluate(alignment,runs,audit,budget,checkpoint,owned):
    rows,lineage = historical.historical.paired_runs(BytesIO(alignment),BytesIO(runs),audit,budget,not owned)
    lines,coverage = intact(rows,lineage,audit)
    assert owned or coverage['intact']==391
    identity = [dict(page=r['page'],line=r['line'],fold=r['fold'],run=r['run'],ids_sha=sha256(encode(r['ids'])).hexdigest(),
                     readings_sha={f:sha256(encode(r['forms'][f])).hexdigest() for f in FORMS}) for r in lines]
    checkpoint(dict(stage='INTACT_SUPPORT',coverage=coverage,identity_sha=sha256(encode(identity)).hexdigest()))
    views = {form:score_form(lines,form,1867000+100*i,audit,budget,checkpoint) for i,form in enumerate(FORMS)}
    decision = decide(views)
    return dict(outcome='KNOWN_INTACT_FUSION_'+decision['status'],decision=decision,views=views,
                coverage=coverage,line_identity=identity,source_policy_counts=lineage['statuses'],
                source_lineage=lineage)


def qualify():
    width.qualify()
    rows = [dict(page='p',line=l,fold=0,ids=[l+'1',l+'2',l+'3'],
                 forms={f:(tuple('onlyfirst'),tuple('ab'),tuple(l)) for f in FORMS})
            for l in ('novel','barrier','split')]
    for audit in (False,True):
        kept,c = intact([*rows,rows[-1]],dict(excluded=[rows[1]]),audit)
        assert [r['line'] for r in kept]==['novel'] and c==dict(known_barrier=1,intact=1,multiple_runs=1)
        projected = prepare(kept,FORMS[0])
        assert len(projected)==2 and projected[-1]['role']==2 and projected[-1]['novel']
        view = lambda t:dict(support=True,forecast={'NOVEL_FINAL':{'contrasts':{
            'CONDITIONAL_FUSE_BASE':dict(mean=t,deletion=[t,t],range=[t,t])}}})
        assert decide({f:view(.2) for f in FORMS})['status']=='POSITIVE'
        assert decide({f:view(0.) for f in FORMS})['status']=='BOUNDED_SMALL'


def fixture():
    records,runs = [],[]
    stock = ('dai','ain','ai','ol','ched','qok','ar','or','om')
    for i in range(123):
        page_name = f'ownedpage{i}'
        for j in range(32):
            line = f'ownedline{j}'
            c = chr(0x100+4*i+j%4)
            words = tuple(stock[(k+i+j)%len(stock)] for k in range(13))+(c+'ar',)
            ids = []
            for w in words:
                idx = len(records)
                rid = f'owned{idx}'
                ids.append(rid)
                records.append(dict(record_id=rid,byte_start=idx,page_event_path=page_name,line_event_path=line,
                    status='accepted',facs=w,dipl=w+'a',**{'class':'marked_changed'},
                    outside_chunks=['',''],spans=[dict(facs=dict(text=w),dipl=dict(text=w+'a'))]))
            parts = [ids[:7],ids[7:]] if j>=4 and j%2==0 else [ids]
            for z in parts:
                runs.append(dict(run_id=f'run{len(runs)}',record_ids=z,page_event_path=page_name,line_event_path=line))
            if j>=4 and j%2==1:
                idx = len(records)
                records.append(dict(record_id=f'owned{idx}',byte_start=idx,page_event_path=page_name,line_event_path=line,
                                    status='excluded',reason='invented barrier'))
    return tuple(b''.join(map(encode,z)) for z in (records,runs))


def run_once(sources,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,historical.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<300
    try:
        with (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal, (
             ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            inputs = []
            for path,h in sources.items():
                budget()
                journal.write(encode(dict(path=path,sha256=h,role='HISTORICAL_E013_DERIVED')))
                journal.flush()
                consumed.append(path)
                inputs.append(historical.read(path,h))
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            result = evaluate(*inputs,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result)) <= 16*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    try:
        qualify()
        sources = {}
        for i,z in enumerate(fixture()):
            p = out+f'/invented_{i}.jsonl.gz'
            with gzip.open(ROOT/p,'xb') as stream:
                stream.write(z)
            sources[p] = base.sha(p)
        for audit in (False,True):
            receipt = run_once(sources,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        r = base.readgz(out+'/producer.json.gz')
        assert r['source_policy_counts']['accepted']>=50000
        assert all(z['support'] and z['finals']==492 for z in r['views'].values())
        assert r['coverage']['known_barrier']>1000 and r['coverage']['multiple_runs']>1000
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact intact mask and split controls','known normalized spelling and width scores','held historical page folds',
                'both complete invented phases']))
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
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    print(json.dumps(run_once(SOURCE,OUT,audit,freeze)))


if __name__=='__main__':
    main()
