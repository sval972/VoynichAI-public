"""Compare exact lexical repertoire persistence between pages of a group."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1680 as math_support, E1671 as prior
from tools.E1519_cost import working_set
from tools.E1580 import finalize

base,edits,model,encode = prior.base,prior.edits,prior.model,prior.encode
SOURCE = prior.SOURCE
OUT = 'results/E1681'
REG = 'data/metadata/E1681_registration.json'
PROTOCOL = 'experiments/E1681_CROSS_PAGE_REPERTOIRE_PROTOCOL.md'
CODE = 'tools/E1681.py'
LAWS = ('IID','PAGE','GROUP')
ALPHA = math_support.ALPHA
SIGN_FLOOR = 1e-10


def support(queries):
    previous = defaultdict(set)
    groups,n = set(),0
    for _,r,key in queries:
        cell = math_support.cell(r,key)
        seen = previous[r['group'],cell]
        if seen-{r['page']}:
            groups.add(r['group'])
            n += 1
        seen.add(r['page'])
    return dict(cross_page=n,cross_page_groups=len(groups),words=len(queries))


def score(queries,tables,stocks,audit,budget):
    masses,base_prob = {},{}
    groups,q_by_cell = defaultdict(list),defaultdict(dict)
    state = {k:defaultdict(Counter) for k in ('PAGE','GROUP')}
    proof = {k:defaultdict(list) for k in state}
    for word,row,key in queries:
        budget()
        fold,role = row['fold'],row['role']
        novel = row['novel']
        slot = (role,*key)
        if slot not in masses:
            masses[slot] = prior.masses(role,stocks[key],tables[fold],audit,budget)[0]['SPLICE']
        if (slot,word) not in base_prob:
            spelling = model.baseline(role,word,tables[fold],audit)
            active,_ = stocks[key].probabilities(word)
            p = (1-model.ACTIVE)*spelling+model.ACTIVE*active['SPLICE']
            mass = masses[slot]
            base_prob[slot,word] = float(p)/(1-mass if novel else mass)
        q = base_prob[slot,word]
        assert 0<q<=1+1e-12 and (word not in stocks[key].words)==novel
        cell = math_support.cell(row,key)
        assert q_by_cell[cell].setdefault(word,q)==q
        group,page = row['group'],row['page']
        scopes = {'PAGE':(group,page,cell),'GROUP':(group,group,cell)}
        histories = {k:state[k][scopes[k]] for k in state}
        previous = histories['GROUP']
        assert histories['PAGE'].keys()<=previous.keys()
        base_repeat = fsum(q_by_cell[cell][x] for x in previous)
        assert base_repeat<=1+1e-12
        base_repeat = min(1.,base_repeat)
        observed = word in previous
        bits,expected = dict(IID=log2(q)),dict(IID=base_repeat)
        for k,c in histories.items():
            n = c.total()
            bits[k] = log2((ALPHA*q+c[word])/(ALPHA+n))
            expected[k] = (ALPHA*base_repeat+n)/(ALPHA+n)
            proof[k][scopes[k]].append(word)
        groups[group].append(dict(bits=bits,expected=expected,observed=observed,novel=novel,
            identity=[row['locus'],row['position'],page,group,list(cell),row['word_sha256']],base=q,
            prior_counts=[[c.total(),c[word]] for c in histories.values()],base_repeat=base_repeat))
        for c in histories.values():
            c[word] += 1
    if audit:
        for law,blocks in proof.items():
            verified = defaultdict(list)
            for (g,_,cell),words in blocks.items():
                verified[g].append(math_support.count_product(words,q_by_cell[cell]))
            assert all(abs(fsum(verified[g])-fsum(r['bits'][law] for r in rows))<1e-9
                       for g,rows in groups.items())
    return groups,[[list(k),v] for k,v in sorted(masses.items())]


def contrasts(groups,audit,index):
    boot = base.reference_bootstrap if audit else base.bootstrap
    n = len(groups)
    outcome = {}
    for a,b in combinations(LAWS,2):
        rows = [dict(group=g,glyphs=len(r),gain_bits=fsum(x['bits'][a]-x['bits'][b] for x in r))
                for g,r in sorted(groups.items())]
        summary = boot(rows,1681000+index)
        summary['summary']['negative_groups'] = sum(r['gain_bits']/r['glyphs']<-SIGN_FLOOR for r in rows)
        outcome[f'{a}-{b}'] = summary
    observed = 1000*fsum(sum(r['observed'] for r in row)/len(row) for row in groups.values())/n
    rates = {}
    for k in LAWS:
        predicted = 1000*fsum(fsum(r['expected'][k] for r in row)/len(row) for row in groups.values())/n
        rates[k] = dict(expected=predicted,passes=abs(predicted-observed)<=5)
    return dict(contrasts=outcome,observed_repeat=observed,rates=rates)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=(80,12)):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views,prepared = {},{}
    for name in edits.VIEWS:
        words,ledger,coverage = prior.prior.previous.project(entries[name],budget)
        queries,rejected,tables,stocks,roster = prior.prior.prepare(words,audit,budget)
        assert owned or (len(queries),sum(r['novel'] for _,r,_ in queries))==prior.EXPECTED[name]
        counts = support(queries)
        views[name] = dict(support=counts,identities=ledger,coverage=coverage,rejected=rejected,stock=roster)
        prepared[name] = queries,tables,stocks
        checkpoint(dict(view=name,support=counts))
    if any(v['support']['cross_page']<limits[0] or v['support']['cross_page_groups']<limits[1] for v in views.values()):
        return dict(outcome='UNASSESSABLE_CROSS_PAGE_REPERTOIRE_SUPPORT',views=views,source_policy_counts=policy)
    for i,name in enumerate(edits.VIEWS):
        group,membership = score(*prepared[name],audit,budget)
        novel = {g:[r for r in row if r['novel']] for g,row in group.items()}
        novel = {g:r for g,r in novel.items() if r}
        compact = [[r['identity'],r['novel'],r['base'],r['prior_counts'],r['base_repeat'],r['observed'],
                    [r['bits'][k] for k in LAWS],[r['expected'][k] for k in LAWS]]
                   for _,rows in sorted(group.items()) for r in rows]
        views[name].update(all=contrasts(group,audit,i),novel=contrasts(novel,audit,i),membership=membership,
             scored=compact,fields=['identity','novel','base','prior_counts','base_repeat','observed','bits','expected'],
             law_order=LAWS)
        checkpoint(dict(view=name,scored=len(compact)))
    def wins(law,rival):
        direct = LAWS.index(law)<LAWS.index(rival)
        sign = 1 if direct else -1
        key = f'{law}-{rival}' if direct else f'{rival}-{law}'
        return all(sign*v['all']['contrasts'][key]['summary']['mean']>.02 and
                   sign*v['all']['contrasts'][key]['summary']['low' if direct else 'high']>1e-10
                   for v in views.values())
    winners = [law for law in LAWS if all(wins(law,r) for r in LAWS if r!=law)]
    assert len(winners)<=1
    rates = {law:all(v['all']['rates'][law]['passes'] for v in views.values()) for law in LAWS}
    return dict(outcome=(winners[0]+'_WINS' if winners else 'UNRESOLVED_CROSS_PAGE_REPERTOIRE'),
                rates=rates,views=views,source_policy_counts=policy)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        return finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def qualify():
    math_support.qualify()
    zero = {k:0. for k in LAWS}
    groups = {str(i):[dict(bits=zero|{'GROUP':(1e-16 if i%2 else -1e-16)},
                           expected=zero,observed=False)] for i in range(22)}
    for audit in (False,True):
        result = contrasts(groups,audit,0)
        assert all(q['summary']['negative_groups']==0 for q in result['contrasts'].values())


def fixture():
    for row,split,folds in prior.fixture():
        g = row['folio_group']
        i = row['source_line_start']
        split[g]['pages'] = [g+'r',g+'v']
        page = g+'rv'[((i-1)//(45*8))%2]
        yield row | dict(locus_id=page+'.'+str(i)),split,folds


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert sum(len(v['scored']) for v in r['views'].values())==17676
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact single-page marginals','independent count-product log likelihood','cross-page support',
                'roundoff-safe sign counts','17,676 full-size rows','complete gzip and audit']))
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
    source = prior.prior.owned_source
    split,folds = base.load(source.SPLIT),base.load(source.FOLDS)['folds']
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__ == '__main__':
    main()
