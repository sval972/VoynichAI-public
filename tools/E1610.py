"""Compare same-word overlap across marked and ordinary recorded lines."""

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
from src.statistics import paragraph_word_overlap as model
from tools import E1591 as links, E1599 as frame
from tools.E1519_cost import working_set
from tools.E1580 import finalize

base,encode,convert = frame.base,frame.encode,frame.convert
OUT = 'results/E1610'
REG = 'data/metadata/E1610_registration.json'
PROTOCOL = 'experiments/E1610_PARAGRAPH_OVERLAP_PROTOCOL.md'
SOURCES = frame.SOURCE | links.EDGE_SHA
CATEGORIES = ('ORDINARY','MARKED')


def prepare(records,edges,split,budget):
    pages = {}
    identities = []
    for locus,r in sorted(records.items()):
        budget()
        words,units = r['tokens'][1:],r['units'][1:]
        page = pages.setdefault(r['page'],dict(group=r['group'],words=[],cells=defaultdict(list),lines={},edges=[]))
        assert page['group']==r['group']
        indices = []
        for i,(word,u) in enumerate(zip(words,units,strict=True)):
            role = 'FIRST' if i==0 else 'LAST' if i==len(words)-1 else 'BODY'
            key = role,len(word),len(u),word.startswith('q'),word.endswith('y')
            index = len(page['words'])
            page['cells'][key].append(index)
            page['words'].append(word)
            indices.append((index,key))
        page['lines'][locus] = indices
        identities.append(dict(locus=locus,page=r['page'],group=r['group'],fold=r['fold'],source=r['role'],
                               tail_sha256=sha256(encode(words)).hexdigest(),words=len(words)))
    table = {}
    for edge in edges:
        budget()
        locus,page,group,nxt = (edge[k] for k in ('locus','page','group','next_locus'))
        assert locus not in table and split[group]['split']=='train' and page in split[group]['pages']
        assert links.ordinal(locus)[0]==page
        if nxt is None:
            assert edge['reason']=='no_eligible_consecutive_next' and not edge['eligible']
            status = 'NO_CONSECUTIVE_NEXT'
        else:
            assert links.ordinal(nxt)==(page,links.ordinal(locus)[1]+1)
            assert edge['reason'] in (None,'paragraph_boundary') and edge['eligible'] is (edge['reason'] is None)
            status = 'NOT_TWO_STRICT_LINES'
            if locus in records and nxt in records:
                assert all((r['page'],r['group'])==(page,group) for r in (records[locus],records[nxt]))
                assert records[locus]['fold']==records[nxt]['fold']
                status = 'ORDINARY' if edge['eligible'] else 'MARKED'
                pages[page]['edges'].append((locus,nxt,status))
        table[locus] = dict(edge=edge,disposition=status)
    for page in pages.values():
        page['edges'].sort()
    return pages,identities,table


def equality_matrix(page,audit):
    tables = {k:Counter(page['words'][i] for i in positions) for k,positions in page['cells'].items()}
    probabilities = {}
    output = []
    for a,b,category in page['edges']:
        left,right = (page['lines'][locus] for locus in (a,b))
        expected,mobile = Fraction(),0
        for _,u in left:
            for _,v in right:
                key = tuple(sorted((u,v)))
                if key not in probabilities:
                    probabilities[key] = model.probability(tables[u],tables[v],u==v,audit)
                p = probabilities[key]
                expected += p
                mobile += 0<p<1
        obs = model.overlap([page['words'][i] for i,_ in left],[page['words'][i] for i,_ in right],audit)
        output.append(dict(left=a,right=b,category=category,slots=len(left)*len(right),
                           expected=str(expected),observed=obs,mobile=mobile))
    return output


def matched_pages(pages,audit,budget):
    matched,all_edges,groups = {},[],defaultdict(lambda:{k:Counter() for k in CATEGORIES})
    for name,page in sorted(pages.items()):
        budget()
        parts = equality_matrix(page,audit)
        present = {r['category'] for r in parts}==set(CATEGORIES)
        all_edges.extend(r | dict(page=name,group=page['group'],matched_page=present) for r in parts)
        if not present:
            continue
        matched[name] = page
        g = groups[page['group']]
        for r in parts:
            values = g[r['category']]
            for k in ('slots','observed','mobile'):
                values[k] += r[k]
            values['expected'] += Fraction(r['expected'])
            values['links'] += 1
    return matched,all_edges,dict(sorted(groups.items()))


def evaluate_view(pages,groups,audit,index,budget,draws):
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    actual,per_group = {},[]
    for group,parts in groups.items():
        rates = {k:Fraction(1000*(r['observed']-r['expected']),r['slots']) for k,r in parts.items()}
        per_group.append(dict(group=group,details={k:dict(r) | dict(expected=str(r['expected']))
                                                   for k,r in parts.items()},
                              residual={k:str(v) for k,v in rates.items()},
                              difference=str(rates['ORDINARY']-rates['MARKED'])))
        actual[group] = {k:Fraction(1000*r['observed'],r['slots']) for k,r in parts.items()}
    actual_gap = sum(r['ORDINARY']-r['MARKED'] for r in actual.values())/len(actual)
    comparisons = {}
    for j,k in enumerate((*CATEGORIES,'DIFFERENCE')):
        values = [(r['group'],Fraction(r['difference'] if k=='DIFFERENCE' else r['residual'][k])) for r in per_group]
        c = bootstrap([dict(group=g,glyphs=1,gain_bits=float(x)) for g,x in values],1610100+10*index+j)
        c['summary']['negative_groups'] = sum(x<0 for _,x in values)
        comparisons[k] = c
    rng = Random(1610000+index)
    references = []
    for _ in range(draws):
        budget()
        counts = defaultdict(Counter)
        digest = sha256()
        for name,page in pages.items():
            words = page['words'].copy()
            for _,indices in sorted(page['cells'].items()):
                source = [page['words'][i] for i in indices]
                rng.shuffle(source)
                for i,w in zip(indices,source,strict=True):
                    words[i] = w
            digest.update(encode((name,words)))
            words_by_locus = {l:[words[i] for i,_ in rs] for l,rs in page['lines'].items()}
            for a,b,k in page['edges']:
                counts[page['group']][k] += model.overlap(words_by_locus[a],words_by_locus[b],audit)
        score = sum(Fraction(1000*counts[g]['ORDINARY'],r['ORDINARY']['slots'])-
                    Fraction(1000*counts[g]['MARKED'],r['MARKED']['slots']) for g,r in groups.items())/len(groups)
        references.append(dict(observed_rate_difference=str(score),assignment_sha256=digest.hexdigest()))
    values = [Fraction(r['observed_rate_difference']) for r in references]
    return dict(groups=per_group,comparisons=comparisons,draws=references,actual_rate_difference=str(actual_gap),
                references_at_least=sum(x>=actual_gap for x in values),references_at_most=sum(x<=actual_gap for x in values))


def decision(views):
    if all(v['comparisons']['ORDINARY']['summary']['low']>1 and v['comparisons']['DIFFERENCE']['summary']['low']>1
           and v['references_at_least']==0 for v in views.values()):
        return 'MARKED_BREAK_REDUCES_LEXICAL_OVERLAP'
    if all(v['comparisons']['MARKED']['summary']['low']>1 and v['comparisons']['DIFFERENCE']['summary']['high']<-1
           and v['references_at_most']==0 for v in views.values()):
        return 'MARKED_BREAK_ENHANCES_LEXICAL_OVERLAP'
    if all(v['comparisons']['DIFFERENCE']['summary']['low']>-1 and v['comparisons']['DIFFERENCE']['summary']['high']<1
           for v in views.values()):
        return 'SMALL_MARKED_BREAK_OVERLAP_DIFFERENCE'
    return 'UNRESOLVED_MARKED_BREAK_LEXICAL_OVERLAP'


def evaluate(raw,zl_edges,it_edges,split,folds,audit,budget,checkpoint,owned=False,limits=(12,8,6),draws=199):
    entries,policies = convert.parse_records(raw,split,folds,audit,budget,owned)
    frames, ledgers, support = {},{},{}
    for v,edges in zip(convert.VIEWS,(zl_edges,it_edges),strict=True):
        assert owned or sum(r['eligible'] for r in edges)==links.EDGE_COUNTS[v]
        pages,identities,table = prepare(entries[v],edges,split,budget)
        matched,details,groups = matched_pages(pages,audit,budget)
        n = {k:sum(x[k]['links'] for x in groups.values()) for k in CATEGORIES}
        movable = sum(all(x[k]['mobile']>0 for k in CATEGORIES) for x in groups.values())
        support[v] = dict(matched_pages=len(matched),matched_groups=len(groups),matched_links=n,
                          mobile_in_both=movable,original_edge_dispositions=dict(Counter(r['disposition'] for r in table.values())),
                          passes=min(n.values())>=limits[0] and len(groups)>=limits[1] and movable>=limits[2])
        ledgers[v] = dict(lines=identities,edges=table,qualified=details)
        frames[v] = matched,groups
    checkpoint(dict(stage='PARAGRAPH_OVERLAP_SUPPORT',support=support))
    out = dict(support=support,ledgers=ledgers,source_policy_counts=policies)
    if not all(s['passes'] for s in support.values()):
        return out | dict(outcome='UNASSESSABLE_MARKED_BREAK_OVERLAP_SUPPORT')
    views = {}
    for i,(v,(matched,groups)) in enumerate(frames.items()):
        views[v] = evaluate_view(matched,groups,audit,i,budget,draws)
        checkpoint(dict(stage='PARAGRAPH_OVERLAP_VIEW_COMPLETE',view=v))
    return out | dict(outcome=decision(views),views=views)


def fixture():
    raw,split,folds = frame.fixture()
    codes = {c:'A'+str(i) for i,c in enumerate('abcd',1)}
    rows,edges = [],{v:[] for v in convert.VIEWS}
    for line in raw.splitlines():
        original = json.loads(line)
        if not original['locus_id'].endswith('.1'):
            continue
        group = original['folio_group']
        page = group+'r'
        view = original['source']+'_EVA'
        for i,w in enumerate(('bbb','bbb','ddd'),1):
            words = ['a','a',w,w,'c']
            units = [[codes[c] for c in w] for w in words]
            spans = [[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(seq)] for seq in units]
            locus = f'{page}.{i}'
            rows.append(original | dict(locus_id=locus,tokens=words,units=units,spans=spans))
            edges[view].append(dict(locus=locus,page=page,group=group,next_locus=f'{page}.{i+1}' if i<3 else None,
                                    eligible=i==1,reason=(None,'paragraph_boundary','no_eligible_consecutive_next')[i-1]))
    return b''.join(map(encode,rows)),edges,split,folds


def owned():
    folder = f'{OUT}/owned/{time.time_ns()}'
    p,q,r = folder+'/invented.jsonl.gz',folder+'/zl.json.gz',folder+'/it.json.gz'
    start = time.monotonic()
    base.write(folder+'/started.json',dict(source_payload_reads=0))
    try:
        raw,edges,split,folds = fixture()
        for path,content in zip((p,q,r),(raw,*(encode(edges[v]) for v in convert.VIEWS)),strict=True):
            with (ROOT/path).open('xb') as stream:
                stream.write(gzip.compress(content,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            inputs = [links.read_archive(path,base.sha(path),path==p) for path in (p,q,r)]
            result = evaluate(*inputs,split,folds,audit,noop,noop,True,(1,1,1),19)
            z = result['views']['ZL_EVA']['groups'][0]['details']
            assert z['ORDINARY']['expected']==z['MARKED']['expected']=='58/15'
            assert (z['ORDINARY']['observed'],z['MARKED']['observed'])==(6,2)
            receipt = finalize(result,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refused = evaluate(raw,*(edges[v] for v in convert.VIEWS),split,folds,False,noop,noop,True)
        assert refused['outcome']=='UNASSESSABLE_MARKED_BREAK_OVERLAP_SUPPORT'
        checks = dict(status='PASS', actual_gzip_json_and_json_lines=True, fixed_page_exact_expectation=True,
                      marked_and_ordinary_matched=True, no_source_index_order_required=True,
                      complete_candidate=True, support_refusal=True,
                      maximum_owned_delta=receipt['maximum_audit_delta'],seconds=time.monotonic()-start)
        base.write(folder+'/complete.json',checks)
        print(json.dumps(checks | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(error_type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,'tools/E1610.py','src/statistics/paragraph_word_overlap.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,sources=SOURCES,role='TRAIN_ONLY'))
    start,peak,consumed = time.monotonic(),0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start < 180, 'TIME_CAP'
        peak = max(peak,working_set())
        assert peak < 512*1024**2, 'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('xb') as journal, (
                ROOT/OUT/f'{phase}_progress.jsonl').open('xb') as progress:
            inputs = []
            for path,digest in SOURCES.items():
                budget()
                journal.write(encode(dict(path=path,sha256=digest)))
                journal.flush()
                consumed.append(path)
                inputs.append(links.read_archive(path,digest,path in frame.SOURCE))

            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2

            role = frame.prior.previous
            result = evaluate(*inputs,base.load(role.SPLIT),base.load(role.FOLDS)['folds'],audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),consumed=consumed,
                   remaining_passes_retired=True))
        raise


if __name__=='__main__':
    main()
