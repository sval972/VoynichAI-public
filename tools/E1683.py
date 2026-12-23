"""Compare exact and edited reuse of preceding same-page spellings."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import fsum, log2
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1672 as generation, E1671 as owned_source
from tools.E1519_cost import working_set
from tools.E1580 import finalize

prior = generation.prior
base,edits,model,encode = prior.base,prior.edits,prior.model,prior.encode
SOURCE = prior.SOURCE
OUT = 'results/E1683'
REG = 'data/metadata/E1683_registration.json'
PROTOCOL = 'experiments/E1683_PAGE_HISTORY_EDIT_PROTOCOL.md'
CODE = 'tools/E1683.py'
LAWS = ('STATIC','COPY','EDIT')
METRICS = generation.METRICS
REPLICATES = 49
PRIOR = 7


def history_key(row,key):
    return row['page'],key[1:]


def ordered(queries,lines):
    offsets = {r['locus']:r['conversion_identity']['source_line_start'] for r in lines}
    return sorted(queries,key=lambda x:(x[1]['group'],x[1]['page'],offsets[x[1]['locus']],
                                       x[1]['locus'],x[1]['position']))


def hits(word,history,audit,alphabet=model.ALPHABET):
    if audit:
        return sum(n for donor,n in history.items() if
                   sum(a!=b for a,b in zip(word,donor,strict=True))==1)
    return sum(history[word[:i]+c+word[i+1:]] for i in range(1,len(word)-1)
               for c in alphabet if c!=word[i])


def probabilities(q,n,repeat,mutations,moves):
    return dict(STATIC=q,COPY=(PRIOR*q+repeat)/(PRIOR+n),
                EDIT=(PRIOR*q+Fraction(mutations,moves))/(PRIOR+n))


def sample_support(queries):
    histories = defaultdict(Counter)
    opportunities,novel = 0,0
    active_groups,novel_groups = set(),set()
    for w,row,key in queries:
        previous = histories[history_key(row,key)]
        if previous:
            opportunities += 1
            active_groups.add(row['group'])
        if row['novel'] and not previous[w]:
            novel += 1
            novel_groups.add(row['group'])
        previous[w] += 1
    return dict(words=len(queries),active=opportunities,active_groups=len(active_groups),
                novel=novel,novel_groups=len(novel_groups))


def score(queries,tables,stocks,audit,index,budget):
    histories = defaultdict(Counter)
    groups,base_table,rows = defaultdict(list),{},[]
    for word,row,key in queries:
        budget()
        slot = (row['role'],*key,row['word_sha256'])
        if slot not in base_table:
            b = model.baseline(row['role'],word,tables[key[0]],audit)
            a,_ = stocks[key].probabilities(word)
            base_table[slot] = (1-model.ACTIVE)*b+model.ACTIVE*a['SPLICE']
        q = base_table[slot]
        earlier = histories[history_key(row,key)]
        n,copy,edit = earlier.total(),earlier[word],hits(word,earlier,audit)
        p = probabilities(q,n,copy,edit,(len(word)-2)*(len(model.ALPHABET)-1))
        assert all(0<v<=1 for v in p.values())
        bits = {k:log2(v.numerator)-log2(v.denominator) for k,v in p.items()}
        novel = row['novel'] and not copy
        groups[row['group']].append((novel,bits))
        rows.append([row['locus'],row['position'],row['group'],list(slot),novel,n,copy,edit,[bits[k] for k in LAWS]])
        earlier[word] += 1
    boot = base.reference_bootstrap if audit else base.bootstrap
    result = {}
    for j,c in enumerate(('ALL','NOVEL')):
        contrasts = {}
        for a,b in combinations(LAWS,2):
            rows_by_group = []
            for g,x in sorted(groups.items()):
                gains = [p[a]-p[b] for n,p in x if c=='ALL' or n]
                if gains:
                    rows_by_group.append(dict(group=g,glyphs=len(gains),gain_bits=fsum(gains)))
            s = boot(rows_by_group,1683000+2*index+j)
            s['summary']['negative_groups'] = sum(r['gain_bits']/r['glyphs']<-1e-10 for r in rows_by_group)
            contrasts[f'{a}-{b}'] = s
        result[c] = contrasts
    return dict(contrasts=result,scored=rows,
        fields=['locus','position','group','base_slot','novel','history_n','copy_hits','edit_paths','log2'],
        base_forecasts=[[list(k),str(v)] for k,v in sorted(base_table.items())],law_order=LAWS)


def mutate(word,rng):
    pos = 1+rng.randrange(len(word)-2)
    alphabet = model.ALPHABET
    rank = rng.randrange(len(alphabet)-1)
    char = alphabet[rank+int(rank>=alphabet.index(word[pos]))]
    return word[:pos]+char+word[pos+1:]


def generate(frame,samplers,stock,law,rng,budget):
    histories = defaultdict(list)
    output = []
    for i,(role,key,page) in enumerate(frame):
        if i%1024==0:
            budget()
        earlier = histories[page,key[1:]]
        n = len(earlier)
        rank = rng.randrange(n+PRIOR) if n and law!='STATIC' else n
        if rank<n:
            word = earlier[rank]
            if law=='EDIT':
                word = mutate(word,rng)
        elif rng.randrange(8)==0:
            word = generation.active('SPLICE',stock[key][0],rng)
        else:
            word = samplers[key[0]].baseline(role,key[1:],rng)
        output.append(word)
        if law!='STATIC':
            earlier.append(word)
    return output


def panel(queries,tables,stocks,audit,index,budget,checkpoint):
    layout,opportunities = generation.plan(queries)
    actual = [w for w,_,_ in queries]
    frame = [(r['role'],key,r['page']) for _,r,key in queries]
    shape_frame = [(role,key) for role,key,_ in frame]
    stock = {k:(tuple(sorted(s.words)),s.words) for k,s in stocks.items()}
    samplers = {f:generation.Sampler(t,audit) for f,t in tables.items()}
    observed_count,observed = generation.panel(actual,layout,shape_frame,stock)
    del actual
    models = {}
    for k,law in enumerate(LAWS):
        rows = []
        for rep in range(REPLICATES):
            budget()
            seed = 1683100+10000*index+100*k+rep
            drawn = generate(frame,samplers,stock,law,Random(seed),budget)
            details,rates = generation.panel(drawn,layout,shape_frame,stock)
            rows.append(dict(seed=seed,hash=sha256(encode(drawn)).hexdigest(),details=details,rates=rates))
            if rep%10==9 or rep==REPLICATES-1:
                checkpoint(dict(law=law,replicates=rep+1,view_index=index,last_hash=rows[-1]['hash']))
        summary = {}
        for j,m in enumerate(METRICS):
            vals = [r['rates'][j] for r in rows]
            o,mean = observed[j],fsum(vals)/len(vals)
            low,high = min(vals),max(vals)
            summary[m] = dict(observed=o,mean=mean,low=low,high=high,passes=low<=o<=high and abs(o-mean)<=5)
        models[law] = dict(draws=rows,summary=summary,passes=all(x['passes'] for x in summary.values()))
    return dict(opportunities=opportunities,observed=observed,observed_group_counts=observed_count,models=models)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False,limits=(300,20,50,12)):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views,prepared = {},{}
    for v in edits.VIEWS:
        words,identities,coverage = prior.previous.project(entries[v],budget)
        queries,rejected,tables,stocks,roster = prior.prepare(words,audit,budget)
        assert owned or (len(queries),sum(r['novel'] for _,r,_ in queries))==owned_source.EXPECTED[v]
        queries = ordered(queries,identities)
        s = sample_support(queries)
        views[v] = dict(support=s,identities=identities,coverage=coverage,rejected=rejected,stocks=roster)
        prepared[v] = queries,tables,stocks
        checkpoint(dict(view=v,support=s))
    if any(any(v['support'][k]<n for k,n in zip(('active','active_groups','novel','novel_groups'),limits,strict=True))
           for v in views.values()):
        return dict(outcome='UNASSESSABLE_PAGE_HISTORY_SUPPORT',views=views,source_policy_counts=policy)
    for i,v in enumerate(edits.VIEWS):
        views[v].update(score(*prepared[v],audit,i,budget))
        views[v]['panel'] = panel(*prepared[v],audit,i,budget,checkpoint)
    def wins(law,rival):
        direct = LAWS.index(law)<LAWS.index(rival)
        sign = 1 if direct else -1
        key = f'{law}-{rival}' if direct else f'{rival}-{law}'
        return all(sign*c[key]['summary']['mean']>.02 and
                   sign*c[key]['summary']['low' if direct else 'high']>1e-10
                   for v in views.values() for c in v['contrasts'].values())
    winners = [law for law in LAWS if all(wins(law,r) for r in LAWS if r!=law)]
    assert len(winners)<=1
    joint = {law:all(v['panel']['models'][law]['passes'] for v in views.values()) for law in LAWS}
    return dict(outcome=winners[0]+'_WINS' if winners else 'UNRESOLVED_PAGE_HISTORY',
                joint=joint,views=views,source_policy_counts=policy)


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
    generation.qualify()
    words = ['a'+c+'a' for c in 'abc']
    previous = Counter({'aaa':2,'aba':1})
    for audit in (False,True):
        p = [probabilities(Fraction(1,3),3,previous[w],hits(w,previous,audit,'abc'),2) for w in words]
        assert all(sum(q[k] for q in p)==1 for k in LAWS)
        assert p[0]['COPY']>p[0]['STATIC'] and p[2]['EDIT']>p[2]['COPY']
    assert all(x==Fraction(1,7) for x in probabilities(Fraction(1,7),0,0,0,50).values())


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in owned_source.fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert sum(len(v['scored']) for v in r['views'].values())==17676
    assert all(len(m['draws'])==49 for v in r['views'].values() for m in v['panel']['models'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact history proposals','same empty-history law','fixed offset and lag controls','recursive generated history',
                '17,676 full-size rows and 294 draws','gzip and complete audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    source = prior.owned_source
    split,folds = base.load(source.SPLIT),base.load(source.FOLDS)['folds']
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
