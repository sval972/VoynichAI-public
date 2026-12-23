"""Trace repeated EVA signs into the corresponding E008 unit spans."""

from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
import gzip
import json
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import run_representation as model
from tools import E1621 as prior
from tools.E1519_cost import working_set
from tools.E1580 import finalize

base,encode,edits = prior.base,prior.encode,prior.edits
OUT = 'results/E1622'
REG = 'data/metadata/E1622_registration.json'
PROTOCOL = 'experiments/E1622_RUN_REPRESENTATION_PROTOCOL.md'
SOURCE = prior.SOURCE


def read_records(raw,split,folds,audit,budget,owned):
    entries = {v:{} for v in edits.VIEWS}
    policy = Counter()
    for line in raw.splitlines():
        if not line.strip():
            continue
        budget()
        r = json.loads(line)
        src,kind = r['view'].split('|')
        assert r['source']==src and kind in edits.projection.POLICIES
        assert (r['alphabet'],r['source_sha256'])==edits.projection.SOURCE_INFO[src]
        locus,g,f = r['locus_id'],r['folio_group'],r['fold']
        assert r['split']=='train' and split[g]['split']=='train' and f==folds[g]
        policy[r['view']] += 1
        if kind!='strict-v1':
            continue
        page = locus.rsplit('.',1)[0]
        v = src+'_EVA'
        assert page in split[g]['pages'] and locus not in entries[v]
        assert r['span_coordinates']=='policy-normalized token codepoint offsets'
        assert 0<r['source_line_start']<=r['source_line_end']
        words,units,spans = (r[k] for k in ('tokens','units','spans'))
        assert len(words)==len(units)==len(spans) and len(words)>=3
        for w,u,s in zip(words,units,spans,strict=True):
            edits.projection.unit_count(w,u,s,audit)
        entries[v][locus] = dict(group=g,page=page,fold=f,tokens=words[1:],units=units[1:],spans=spans[1:],
                                 identity={k:r[k] for k in edits.ROLE_FIELDS})
    assert owned or policy==edits.POLICY_COUNTS
    return entries,dict(sorted(policy.items()))


def view(records,audit,budget):
    aliases = defaultdict(set)
    ledger = []
    for locus,r in sorted(records.items()):
        budget()
        for word,ss in zip(r['tokens'],r['spans'],strict=True):
            for s in ss:
                aliases[s['code']].add(word[s['start']:s['end']])
        ledger.append(dict(locus=locus,identity=r['identity'],tail_sha256=edits.sha256(encode(r['tokens'])).hexdigest(),
                           span_sha256=edits.sha256(encode(r['spans'])).hexdigest()))
    traces,grouped = [],[]
    for locus,r in sorted(records.items()):
        budget()
        for i,(w,codes,ss) in enumerate(zip(r['tokens'],r['units'],r['spans'],strict=True),1):
            if not re.fullmatch(r'[a-z]+',w):
                continue
            item = {k:r[k] for k in ('page','group','fold')} | dict(locus=locus,position=i,word_sha256=edits.word_hash(w))
            for glyph,start,n in prior.word_runs(w,audit):
                traces.append(item | dict(glyph=glyph,start=start,count=n) | model.trace(start,n,ss,audit))
            for glyph,start,n in model.singleton_runs(codes,aliases,audit):
                grouped.append(item | dict(glyph=glyph,unit_start=start,count=n,code=codes[start]))
    return dict(aliases={c:sorted(ws) for c,ws in sorted(aliases.items())},lines=ledger,traces=traces,grouped=grouped)


def projection_summary(traces,glyph,status_fields,limits):
    selected = [r for r in traces if r['glyph']==glyph]
    multiples = [r for r in selected if r['count']>=2]
    preserve = sum(all(r[k]=='ONE_TO_ONE' for k in status_fields) for r in multiples)
    collapse = sum(all(r[k]!='ONE_TO_ONE' for k in status_fields) for r in multiples)
    n,g = len(multiples),len({r['group'] for r in multiples})
    return dict(runs=len(selected),multiples=n,groups=g,support=n>=limits[0] and g>=limits[1],
                preserve=preserve,lose=collapse,disagree=n-preserve-collapse,
                preserve_exact=str(Fraction(preserve,n)) if n else None,
                lose_exact=str(Fraction(collapse,n)) if n else None,
                statuses={k:dict(Counter(r[k] for r in selected)) for k in status_fields},
                statuses_mult={k:dict(Counter(r[k] for r in multiples)) for k in status_fields})


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=(100,15),group_limits=((200,20),(120,15))):
    entries,policy = read_records(raw,split,folds,audit,budget,owned)
    a,b = (entries[v] for v in edits.VIEWS)
    shared = set()
    for locus in a.keys() & b.keys():
        assert all(a[locus][k]==b[locus][k] for k in ('group','page','fold'))
        if a[locus]['tokens']==b[locus]['tokens']:
            shared.add(locus)
    assert owned or len(shared)==441
    views = {v:view(rows,audit,budget) for v,rows in entries.items()}
    full = {v:{glyph:projection_summary(d['traces'],glyph,('status',),limits) for glyph in prior.SIGNS}
            for v,d in views.items()}
    left,right = ([r for r in views[v]['traces'] if r['locus'] in shared] for v in edits.VIEWS)
    keys = ('group','page','fold','locus','position','word_sha256','glyph','start','count')
    common = []
    for l,r in zip(left,right,strict=True):
        assert all(l[k]==r[k] for k in keys)
        common.append({k:l[k] for k in keys} | dict(left_status=l['status'],right_status=r['status']))
    full['EXACT_SHARED'] = {glyph:projection_summary(common,glyph,('left_status','right_status'),limits) for glyph in prior.SIGNS}
    if not owned:
        assert {v:tuple(d[s]['runs'] for s in prior.SIGNS) for v,d in full.items()}=={
            'ZL_EVA':(912,2239),'IT_EVA':(2318,5397),'EXACT_SHARED':(551,1396)}
    result = {}
    for s in prior.SIGNS:
        rs = [d[s] for d in full.values()]
        if not all(x['support'] for x in rs):
            result[s] = 'UNASSESSABLE_RUN_PROJECTION_SUPPORT'
        elif all(Fraction(x['lose_exact'])>=Fraction(9,10) for x in rs):
            result[s] = 'LITERAL_REPEAT_MOSTLY_LOST_IN_GROUPING'
        elif all(Fraction(x['preserve_exact'])>=Fraction(9,10) for x in rs):
            result[s] = 'LITERAL_REPEAT_MOSTLY_PRESERVED_IN_GROUPING'
        else:
            result[s] = 'MIXED_RUN_PROJECTION'
    checkpoint(dict(stage='RUN_PROJECTION',support=full,decisions=result))
    for i,(v,d) in enumerate(views.items()):
        grouped = d['grouped']
        d['grouped_analysis'] = {}
        for j,glyph in enumerate(prior.SIGNS):
            for h,label in enumerate(('ALL','EXACT_SHARED')):
                rs = grouped if h==0 else [r for r in grouped if r['locus'] in shared]
                counts = prior.count_groups(rs,glyph)
                n,g = sum(sum(c.values()) for c in counts.values()),len(counts)
                minimum,groups = group_limits[h]
                x = dict(runs=n,groups=g,passes=n>=minimum and g>=groups,
                         counts=counts,types=sorted({r['code'] for r in rs if r['glyph']==glyph}))
                if x['passes']:
                    x['analysis'] = prior.analyze(counts,1622000+20*i+5*j+h,audit)
                d['grouped_analysis'][glyph+'_'+label] = x
    return dict(outcome='RUN_REPRESENTATION_DECISIONS',decisions=result,projection=full,views=views,
                common_traces=common,exact_shared_loci=sorted(shared),source_policy_counts=policy)


def fixture():
    raw,split,folds = prior.fixture()
    rows = []
    for line in raw.splitlines():
        r = json.loads(line)
        forms = [['a'],['a','i','i','e','e'],['a','ii','e','e'],['aii','e','e'],['i','i','i','a','ee'],['iie']]
        # Use distinct literal words for distinct valid source-level segmentations.
        forms[2].append('a')
        forms[3].append('i')
        codes = {x:'A'+str(i) for i,x in enumerate(('a','i','e','ii','ee','aii','iie'),1)}
        words,unit_lists,spans = [],[],[]
        for parts in forms:
            words.append(''.join(parts))
            unit_lists.append([codes[s] for s in parts])
            start,ss = 0,[]
            for s in parts:
                ss.append(dict(start=start,end=start+len(s),code=codes[s],rule_line=1))
                start += len(s)
            spans.append(ss)
        rows.append(r | dict(tokens=words,units=unit_lists,spans=spans))
    return b''.join(map(encode,rows)),split,folds


def owned():
    folder = OUT+'/owned/'+str(time.time_ns())
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        ss = [dict(start=0,end=1,code='A1'),dict(start=1,end=4,code='A2'),dict(start=4,end=5,code='A1')]
        for start,n,status in ((0,1,'ONE_TO_ONE'),(1,3,'PURE_GROUPING'),(2,1,'CROSSES_BOTH'),
                               (2,2,'CROSSES_START'),(1,2,'CROSSES_END')):
            r = model.trace(start,n,ss)
            assert r==model.trace(start,n,ss,True) and r['status']==status
        codes = ['A1','A1','A2','A1','A3','A3']
        aliases = {'A1':{'i'},'A2':{'i','ii'},'A3':{'e'}}
        assert model.singleton_runs(codes,aliases)==model.singleton_runs(codes,aliases,True)==[('i',0,2),('i',3,1),('e',4,2)]
        raw,split,folds = fixture()
        path = folder+'/invented.jsonl.gz'
        with (ROOT/path).open('xb') as s:
            s.write(gzip.compress(raw,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            r = evaluate(edits.read_archive(path,base.sha(path),True),split,folds,audit,noop,noop,True,
                         (1,1),((1,1),(1,1)))
            assert r['decisions']['i']=='MIXED_RUN_PROJECTION'
            assert r['projection']['EXACT_SHARED']['i']['preserve']>0
            assert r['projection']['EXACT_SHARED']['i']['lose']>0
            receipt = finalize(r,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(raw,split,folds,False,noop,noop,True,(10000,15))
        assert set(refused['decisions'].values())=={'UNASSESSABLE_RUN_PROJECTION_SUPPORT'}
        checks = dict(status='PASS',source_payload_reads=0,pure_split_and_grouping=True,
                      all_crossing_boundaries=True,alias_refusal=True,paired_scope=True,
                      support_refusal=True,gzip_json_lines=True,complete_candidate=True,
                      maximum_owned_delta=receipt['maximum_audit_delta'])
        base.write(folder+'/complete.json',checks)
        print(json.dumps(checks | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(error_type=type(error).__name__,error=str(error)))
        raise


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,'tools/E1622.py','src/statistics/run_representation.py'):
        assert edits.sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,source=SOURCE,role='TRAIN_ONLY'))
    start,peak,consumed = time.monotonic(),0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start < 180, 'TIME_CAP'
        peak = max(peak,working_set())
        assert peak < 512*1024**2, 'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2

            p,digest = next(iter(SOURCE.items()))
            base.write(f'{OUT}/{phase}_source_journal.json',dict(path=p,sha256=digest))
            consumed.append(p)
            raw = edits.read_archive(p,digest,True)
            split = base.load('data/metadata/folio_split.json')
            folds = base.load('data/metadata/E005_development_folds.json')['folds']
            result = evaluate(raw,split,folds,audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
