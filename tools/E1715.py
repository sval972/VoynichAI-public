"""Compare role transfer with globally novel scaffold construction."""
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, product
from math import fsum, log2
from pathlib import Path
from random import Random
from statistics import median
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1714 as fresh

reuse,prior = fresh.reuse,fresh.prior
base,page,edits,aligned,encode = fresh.base,fresh.page,fresh.edits,fresh.aligned,fresh.encode
SOURCE = fresh.SOURCE
OUT = 'results/E1715'
REG = 'data/metadata/E1715_registration.json'
PROTOCOL = 'experiments/E1715_ROLE_TRANSFER_VS_NEW_SCAFFOLD_PROTOCOL.md'
CODE = 'tools/E1715.py'
MODELS = ('BASE','TWO','THREE')
ROLES = fresh.ROLES
PANELS = {'FULL':(200,20),'ROLE_UNSEEN':(80,15),'CROSS_ROLE':(35,10),'GLOBAL_NEW':(50,10),'NOVEL_WORD':(50,10)}
METRICS = prior.METRICS+('role_unseen','cross_role','global_new')
MARGINS = prior.TOLERANCE+(.05,.05,.05)


def category(shape,role_seen,global_seen):
    return 0 if shape in role_seen else 1 if shape in global_seen else 2


def group_weights(rows):
    counts = defaultdict(Counter)
    for r in rows:
        counts[r['group']][r['shape']] += 1
    terms = defaultdict(list)
    for g,hist in sorted(counts.items()):
        for s,n in hist.items():
            terms[s].append(n/hist.total())
    return {s:fsum(z)/len(counts) for s,z in terms.items()}


def calibrate(rows,eta,availability,budget):
    by_group = defaultdict(list)
    for r in rows:
        by_group[r['group']].append(r)
    memory = Fraction(str(eta))
    results = defaultdict(list)
    for group,test in sorted(by_group.items()):
        budget()
        fit_roles = defaultdict(set)
        for g,rs in by_group.items():
            if g!=group:
                for r in rs:
                    fit_roles[r['role']].add(r['shape'])
        global_seen = set().union(*fit_roles.values())
        histories = defaultdict(list)
        per_role = defaultdict(list)
        for r in test:
            p,role,s = (r[k] for k in ('page','role','shape'))
            past = histories[p]
            cat = category(s,fit_roles[role],global_seen)
            d = Counter(category(x,fit_roles[role],global_seen) for x in past)
            rho = memory if past else Fraction()
            correction = tuple(Fraction(int(k==cat))-(rho*Fraction(d[k],len(past)) if past else 0)
                               for k in range(3))
            per_role[role].append((*correction,1-rho))
            past.append(s)
        for role,z in per_role.items():
            results[role].append(tuple(sum(x[k] for x in z)/len(z) for k in range(4)))
    measured = {}
    for role in ROLES:
        data = results[role]
        if data:
            gain = [sum(row[k] for row in data)/len(data) for k in range(4)]
            raw = [z/gain[3] for z in gain[:3]]
        else:
            raw = [Fraction(1,3)]*3
        assert sum(raw)==1
        adjusted = [max(Fraction(1,50),x) if ok else Fraction()
                    for x,ok in zip(raw,availability[role],strict=True)]
        prob = [x/sum(adjusted) for x in adjusted]
        assert sum(prob)==1
        measured[role] = dict(raw=list(map(str,raw)),exact=list(map(str,prob)),
                              probabilities=list(map(float,prob)),groups=len(data))
    return measured


def prepare(rows,sign,scaffold,audit):
    global_weights = group_weights(rows)
    global_seen = set(global_weights)
    role_specs = fresh.complements(scaffold,audit)
    lexical = sign=='e'
    specs,availability = {},{}
    for role in ROLES:
        stock = fresh.seen(scaffold,role)
        cross = sorted(global_seen-stock.keys())
        cumulative = list(accumulate(global_weights[s] for s in cross))
        role_q = role_specs[role]
        rest = [fresh.product_prob(s,role,scaffold,role_q['marginals'],lexical) for s in sorted(global_seen)]
        global_q = fsum([1., *(-x for x in rest)]) if audit else 1-fsum(rest)
        role_qmass = role_q['complements'][int(lexical)]
        assert 0<global_q<=role_qmass+1e-12<=1+1e-12
        weights = {s:global_weights[s]/cumulative[-1] for s in cross}
        specs[role] = dict(known=stock,cross=cross,cross_cdf=cumulative,cross_weights=weights,
                           complement=(role_qmass,global_q),marginals=role_q['marginals'])
        availability[role] = bool(stock),bool(cross),True
    return global_seen,specs,availability


def law(fit,role,shape):
    raw = reuse.scaffold_prob(fit['scaffold'],role,shape)
    spec = fit['roles'][role]
    known,transfer,new = fit['masses'][role]['probabilities']
    if shape in spec['known']:
        p = known*spec['known'][shape]
        return raw,p,p
    p = fresh.product_prob(shape,role,fit['scaffold'],spec['marginals'],fit['lexical'])
    two = (transfer+new)*p/spec['complement'][0]
    if shape in spec['cross_weights']:
        three = transfer*spec['cross_weights'][shape]
    else:
        three = new*p/spec['complement'][1]
    assert min(raw,two,three)>0
    return raw,two,three


def novel_draw(fit,role,rng,global_scope):
    scaffold = fit['scaffold']
    spec = fit['roles'][role]
    forbidden = fit['global_seen'] if global_scope else spec['known']
    n = scaffold['roles'].get(role,(0,[],{}))[0]
    for trial in range(1,10001):
        shape = tuple(fresh.draw_seen(scaffold,role,rng)[i] if fit['lexical'] and rng.randrange(n+12)<n
                      else fresh.draw_side(scaffold['open'][i],rng) for i in (0,1))
        if shape not in forbidden:
            return shape,trial
    raise ValueError('NOVEL_DRAW_CAP')


def contrasts(groups,seed,audit):
    table = {g:[fsum(row[i] for row in r) for i in range(3)] for g,r in sorted(groups.items())}
    boot = base.reference_bootstrap if audit else base.bootstrap
    output = {}
    for i,j in product(range(3),repeat=2):
        if i==j:
            continue
        x = [dict(group=g,glyphs=len(groups[g]),gain_bits=z[i]-z[j]) for g,z in table.items()]
        summary = boot(x,seed)['summary']
        summary['negative_groups'] = sum(r['gain_bits']<-1e-10 for r in x)
        output[MODELS[i]+'-'+MODELS[j]] = summary
    absolute = {m:fsum(z[i]/len(groups[g]) for g,z in table.items())/len(groups) for i,m in enumerate(MODELS)}
    return dict(scores=absolute,comparisons=output)


def forecast(rows,fits,seed,audit,budget):
    word_counts,history = defaultdict(Counter),defaultdict(list)
    panels = {k:defaultdict(list) for k in PANELS}
    receipts = []
    for j,r in enumerate(rows):
        if j%100==0:
            budget()
        fit = fits[r['fold']]
        page_id,role,w,s = (r[k] for k in ('page','role','word','shape'))
        past = history[page_id]
        eta = fit['eta'] if past else 0.
        donor = word_counts[page_id][w]/len(past) if past else 0.
        if audit and past:
            assert donor==past.count(w)/len(past)
        cat = category(s,fit['roles'][role]['known'],fit['global_seen'])
        d = prior.duration_pmf('CLOCK',fit['clock'],r['k'],audit)[-1]
        bits = [log2((1-eta)*q*d+eta*donor) for q in law(fit,role,s)]
        novel = w not in fit['stock']
        for k,ok in zip(PANELS,(True,cat>0,cat==1,cat==2,novel),strict=True):
            if ok:
                panels[k][r['group']].append(bits)
        receipts.append(dict(locus=r['locus'],index=r['i'],group=r['group'],category=cat,novel=novel,
                             word_sha=edits.word_hash(w),bits=bits))
        past.append(w)
        word_counts[page_id][w] += 1
    out = {}
    for i,(name,data) in enumerate(panels.items()):
        n = sum(map(len,data.values()))
        a,b = PANELS[name]
        support = dict(words=n,groups=len(data),passes=n>=a and len(data)>=b)
        out[name] = dict(support=support)
        if support['passes']:
            out[name].update(contrasts(data,seed+i,audit))
    return out,receipts


def simulate(rows,fits,seed,budget):
    raw_rng, role_rng, seen_rng, two_rng, three_rng, branch_rng, width_rng, memory_rng = [
        Random(seed+i) for i in range(8)]
    shapes = {m:[] for m in MODELS}
    widths,history,choices = [],defaultdict(list),Counter()
    peak = 0
    for j,r in enumerate(rows):
        if j%500==0:
            budget()
        f = fits[r['fold']]
        role = r['role']
        past = history[r['page']]
        if past and memory_rng.random()<f['eta']:
            k = past[memory_rng.randrange(len(past))]
            for m in MODELS:
                shapes[m].append(shapes[m][k])
            widths.append(widths[k])
            choices['memory'] += 1
        else:
            widths.append(prior.sample_duration('CLOCK',f['clock'],width_rng))
            shapes['BASE'].append(reuse.draw_shape(f['scaffold'],role,raw_rng))
            known,transfer,new = f['masses'][role]['probabilities']
            if role_rng.random()<known:
                x = fresh.draw_seen(f['scaffold'],role,seen_rng)
                shapes['TWO'].append(x)
                shapes['THREE'].append(x)
                choices['role_known'] += 1
            else:
                x,t = novel_draw(f,role,two_rng,False)
                shapes['TWO'].append(x)
                peak = max(peak,t)
                if branch_rng.random()<transfer/(transfer+new):
                    table = f['roles'][role]
                    cdf = table['cross_cdf']
                    shapes['THREE'].append(table['cross'][bisect_right(cdf,three_rng.random()*cdf[-1])])
                    choices['cross_role'] += 1
                else:
                    x,t = novel_draw(f,role,three_rng,True)
                    shapes['THREE'].append(x)
                    peak = max(peak,t)
                    choices['global_new'] += 1
        past.append(j)
    return shapes,widths,dict(branch_counts=dict(choices),max_attempts=peak,
                             width_sha=sha256(encode(widths)).hexdigest())


def metrics(rows,shapes,widths,fits,stocks,sign,links):
    out = prior.outcomes(rows,shapes,widths,stocks,sign,links)
    by_group = defaultdict(Counter)
    for r,s in zip(rows,shapes,strict=True):
        f = fits[r['fold']]
        cat = category(s,f['roles'][r['role']]['known'],f['global_seen'])
        by_group[r['group']][cat] += 1
    cross,new = [fsum(c[k]/c.total() for c in by_group.values())/len(by_group) for k in (1,2)]
    out['metrics'].update(role_unseen=cross+new,cross_role=cross,global_new=new)
    return out


def generate(rows,fits,sign,seed,budget):
    stocks = {k:f['stock'] for k,f in fits.items()}
    links = prior.links(rows)
    observed = metrics(rows,[r['shape'] for r in rows],[r['k'] for r in rows],fits,stocks,sign,links)
    sims,receipts = {m:[] for m in MODELS},[]
    for j in range(39):
        budget()
        paths,widths,receipt = simulate(rows,fits,seed+100*j,budget)
        receipts.append(receipt)
        for m,shapes in paths.items():
            sims[m].append(metrics(rows,shapes,widths,fits,stocks,sign,links))
    summary = {}
    for m,series in sims.items():
        entries = {}
        for k,margin in zip(METRICS,MARGINS,strict=True):
            actual = observed['metrics'][k]
            if actual is None:
                entries[k] = dict(passes=False)
                continue
            vals = [x['metrics'][k] for x in series]
            lo,mid,hi = min(vals),median(vals),max(vals)
            entries[k] = dict(minimum=lo,median=mid,maximum=hi,
                              passes=lo<=actual<=hi and abs(actual-mid)<=margin)
        summary[m] = dict(metrics=entries,passes=observed['links']['passes'] and
                          all(entries[k]['passes'] for k in prior.METRICS))
    return dict(native=observed,summary=summary,simulations=sims,shared=receipts)


def decision(views):
    data = [r['forecasts'] for r in views.values()]
    if not all(r[k]['support']['passes'] for r in data for k in ('FULL','ROLE_UNSEEN','CROSS_ROLE')):
        return dict(score='UNASSESSABLE_ROLE_TRANSFER_SUPPORT',joint=[])
    k = 'THREE-TWO'
    passes = all(r['ROLE_UNSEEN']['comparisons'][k]['mean']>.03 and r['ROLE_UNSEEN']['comparisons'][k]['low']>1e-10
                 and all(r[p]['comparisons'][k]['mean']>0 for p in ('FULL','CROSS_ROLE')) for r in data)
    joint = [m for m in MODELS if all(r['generation']['summary'][m]['passes'] for r in views.values())]
    return dict(score='ROLE_TRANSFER_ADVANTAGE' if passes else 'UNRESOLVED_ROLE_TRANSFER',joint=joint)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    results = {s:{} for s in prior.prefix.SIGNS}
    for i,v in enumerate(prior.prefix.VIEWS):
        for j,s in enumerate(prior.prefix.SIGNS):
            rows,dispositions = reuse.project(entries[v],s,audit,budget)
            fs = sorted({r['fold'] for r in rows})
            if len(fs)<2:
                p = dict(support=dict(words=len(rows),groups=len({r['group'] for r in rows}),passes=False))
                results[s][v] = dict(forecasts={k:p for k in PANELS},dispositions=dispositions)
                continue
            fits,training = {},{}
            for f in fs:
                budget()
                train = [r for r in rows if r['fold']!=f]
                assert not ({r['group'] for r in train}&{r['group'] for r in rows if r['fold']==f})
                eta,info = reuse.nested_eta(train,s,audit,budget)
                clk,_ = reuse.clock(train,audit)
                sc = reuse.scaffold_fit(train,s)
                stock,spec,available = prepare(train,s,sc,audit)
                masses = calibrate(train,eta,available,budget)
                fits[f] = dict(eta=eta,clock=clk,scaffold=sc,global_seen=stock,roles=spec,masses=masses,
                               lexical=s=='e',stock={r['word'] for r in train})
                training[str(f)] = dict(eta=eta,clock=clk,masses=masses,nested=info,
                                       support={k:[len(x['known']),len(x['cross'])] for k,x in spec.items()},
                                       complements={k:x['complement'] for k,x in spec.items()})
            panels,ledger = forecast(rows,fits,1715000+100*i+10*j,audit,budget)
            gen = generate(rows,fits,s,1715100+10000*i+5000*j,budget)
            results[s][v] = dict(forecasts=panels,training=training,generation=gen,
                                 dispositions=dispositions,ledger=ledger)
            checkpoint(dict(view=v,sign=s,support={p:q['support'] for p,q in panels.items()}))
    flags = {s:decision(v) for s,v in results.items()}
    return dict(outcome=flags['i']['score'],decisions=flags,signs=results,source_policy_counts=policy)


def fixture():
    alphabet = aligned.edit.ALPHABET
    safe = ''.join(c for c in alphabet if c not in 'ie')
    codes = '123456789abcdefghijklmnopq'
    def key(g):
        return safe[g%len(safe)]+safe[g//len(safe)%len(safe)]
    for row,split,folds in prior.prefix.prior.prior.bound.fixture():
        g = int(row['folio_group'][1:])
        neighbor = g+1 if g%2==0 else g-1
        own,other = key(g),key(neighbor)
        own_end,other_end = safe[(g//4)%len(safe)]+'r',safe[(neighbor//4)%len(safe)]+'r'
        k = 1+((row['source_line_start']-1)//45)%2
        words = ['dalo']*len(row['tokens'])
        words[1:4] = [own+'i'*k+'l',other+'i'*(3-k)+'l',own+'e'*k+own_end]
        words[-1] = other+'e'*(3-k)+other_end
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row | dict(tokens=words,units=units,spans=spans),split,folds


def qualify():
    rows = [dict(group='A',role='SECOND',shape=('a','l')),dict(group='B',role='LAST',shape=('b','l'))]
    sc = reuse.scaffold_fit(rows,'i')
    stock,spec,available = prepare(rows,'i',sc,True)
    assert category(('a','l'),spec['SECOND']['known'],stock)==0
    assert category(('b','l'),spec['SECOND']['known'],stock)==1
    assert category(('c','l'),spec['SECOND']['known'],stock)==2
    assert available['SECOND']==(True,True,True)
    fit = {'scaffold':sc,'global_seen':stock,'roles':spec,'lexical':False,
           'masses':{role:{'probabilities':(.5,.3,.2)} for role in ROLES}}
    assert law(fit,'SECOND',('a','l'))[1:]==(.5,.5)
    assert law(fit,'SECOND',('b','l'))[2]==.3
    assert novel_draw(fit,'SECOND',Random(2),True)[0] not in stock
    assert len(aligned.edit.coverage.setup.layout_metadata())==2


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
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
            result = evaluate(edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,
            error_type=type(error).__name__,error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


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
    assert all(z['forecasts']['CROSS_ROLE']['support']['passes'] and
               sum(x['branch_counts'].get('cross_role',0) for x in z['generation']['shared'])>0
               for v in r['signs'].values() for z in v.values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact category partition and positive normalized branch probabilities',
                'known role-transfer scaffold and scope loader','complete invented forecast and coupled generation audit']))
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
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
