"""Recover planted historical cuts when the true pieces include unfamiliar words."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
from math import fsum, log2, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1860 as known, E1874 as orientation

base,page,encode = known.base,known.page,known.encode
fusion,historical = known.fusion,known.historical
SOURCE = known.SOURCE
OUT = 'results/E1897'
REG = 'data/metadata/E1897_registration.json'
PROTOCOL = 'experiments/E1897_UNSEEN_PIECE_CUT_PROTOCOL.md'
CODE = 'tools/E1897.py'
FORMS = known.FORMS


LAWS = ('WIDTH','SPELL','WHOLE','NORMAL','SWAP')
STRATA = ('ONE_UNSEEN','BOTH_UNSEEN','BOTH_FAMILIAR')
fixture=known.fixture
CONTRASTS=(('SPELL','WIDTH'),('SPELL','WHOLE'),('NORMAL','SPELL'),('NORMAL','SWAP'),
           ('SWAP','SPELL'),('WHOLE','SPELL'))


def spelling_mass(model,audit):
    @lru_cache(maxsize=20000)
    def probability(encoded):
        n=len(encoded)
        unknown=fusion.spelling.UNKNOWN
        if audit:
            factors=(model.shared.rational(n,i,encoded[max(0,i-2):i],unknown,c)
                     for i,c in enumerate(encoded))
            return float(prod(factors))
        factors=(model.shared.distribution(n,i,encoded[max(0,i-2):i],unknown)[0][c]
                 for i,c in enumerate(encoded))
        return prod(factors)
    return probability


def cut_laws(word,model,probability):
    encoded=model.shared.convert(word)
    n=len(word)
    widths,_=model.cuts(n)
    values=[{} for _ in LAWS]
    for j,count in widths.items():
        k=n-j
        left,right=encoded[:j],encoded[j:]
        spell=probability(left)*probability(right)
        whole=model.parts.words[left]*model.parts.words[right]/count
        if j in model.p_tot and k in model.s_tot:
            denominator=model.p_tot[j]*model.s_tot[k]
            normal=model.prefix[j][left]*model.suffix[k][right]/denominator
            swapped=model.suffix[j][left]*model.prefix[k][right]/denominator
        else:
            normal=swapped=spell
        masses=(1.,spell,(spell+whole)/2,(spell+normal)/2,(spell+swapped)/2)
        for out,mass in zip(values,masses,strict=True):
            out[j]=count*mass
            assert out[j]>0.
    return values


def assess(cut_laws,true_cut):
    log_prob,guess=[],[]
    for distribution in cut_laws:
        total=fsum(distribution.values())
        p=distribution[true_cut]/total
        log_prob.append(log2(p))
        maximum=max(distribution.values())
        tied=[j for j,q in distribution.items() if abs(q-maximum)<=maximum*1e-12]
        guess.append(1./len(tied) if true_cut in tied else 0.)
    return log_prob,guess


def query_pairs(rows,form,stock,model,budget):
    groups=defaultdict(lambda:defaultdict(list))
    details=Counter()
    ledger=sha256()
    probability=spelling_mass(model,model.audit)
    for i,r in enumerate(rows):
        if i%100==0:
            budget()
        words=r['forms'][form]
        for j,(left,right) in enumerate(zip(words,words[1:])):
            details['eligible_adjacency']+=1
            joined=left+right
            if joined in stock:
                details['joined_familiar']+=1
                continue
            if any(c not in model.shared.alphabet for c in joined):
                details['unrepresentable']+=1
                continue
            allowed,_=model.cuts(len(joined))
            if len(left) not in allowed or len(allowed)<2:
                details['no_competing_width']+=1
                continue
            novel=int(left not in stock)+int(right not in stock)
            panel=STRATA[novel-1] if novel else 'BOTH_FAMILIAR'
            values=cut_laws(joined,model,probability)
            log_probability,hit=assess(values,len(left))
            if novel:
                assert values[2][len(left)]==values[1][len(left)]/2
            groups[panel][r['page']].append((log_probability,hit,len(allowed)))
            details[panel]+=1
            ledger.update(encode([r['page'],r['run'],j,len(left),len(joined),panel,len(allowed)]))
    return groups,dict(details),ledger.hexdigest()


def summarize(groups,seed,audit):
    ledger={}
    for page,z in groups.items():
        n=len(z)
        ledger[page]=dict(pairs=n,
            score=[fsum(row[0][i] for row in z)/n for i in range(len(LAWS))],
            accuracy=[fsum(row[1][i] for row in z)/n for i in range(len(LAWS))],
            cuts=fsum(row[2] for row in z)/n)
    n=len(ledger)
    pairs=sum(z['pairs'] for z in ledger.values())
    support=n>=25 and pairs>=200
    out=dict(pages=n,pairs=pairs,support=support,ledger=ledger,models={},contrasts={})
    if n<2:
        return out
    out['models']={name:dict(score=fsum(z['score'][i] for z in ledger.values())/n,
                         accuracy=fsum(z['accuracy'][i] for z in ledger.values())/n)
                   for i,name in enumerate(LAWS)}
    for j,(a,b) in enumerate(CONTRASTS):
        left,right=LAWS.index(a),LAWS.index(b)
        gains={g:z['score'][left]-z['score'][right] for g,z in ledger.items()}
        effect=fusion.effects.effect(gains,seed+j,audit)[0]
        effect['passes']=support and min(effect['mean'],*effect['deletion'])>.025 and effect['range'][0]>0.
        out['contrasts'][a+'_minus_'+b]=effect
    return out


def evaluate(aligned,runs,audit,budget,checkpoint,owned):
    rows,policy=historical.historical.paired_runs(BytesIO(aligned),BytesIO(runs),audit,budget,not owned)
    views={}
    for i,form in enumerate(FORMS):
        groups={k:{} for k in STRATA}
        coverage={}
        for held in sorted({r['fold'] for r in rows}):
            budget()
            train=[r for r in rows if r['fold']!=held]
            query=[r for r in rows if r['fold']==held]
            assert not ({r['page'] for r in train}&{r['page'] for r in query})
            stock={w for r in train for w in r['forms'][form]}
            fit=[dict(word=w,role=0,locus=r['run'],i=j) for r in train for j,w in enumerate(r['forms'][form])]
            model=orientation.OrientationLaw(fit,audit)
            assert sum(model.parts.words.values())==len(fit)
            assert not any(c not in model.shared.alphabet for w in stock for c in w)
            result,details,identity=query_pairs(query,form,stock,model,budget)
            for k in STRATA:
                assert not groups[k].keys()&result[k].keys()
                groups[k].update(result[k])
            coverage[str(held)]=details|dict(match_identity=identity)
            checkpoint(dict(form=form,fold=held,counts=details))
        views[form]=dict(panels={k:summarize(groups[k],1897000+100*i+10*j,audit)
                        for j,k in enumerate(STRATA)},coverage=coverage)
    focal=[v['panels']['ONE_UNSEEN'] for v in views.values()]
    support=all(z['support'] for z in focal)
    def clears(*contrasts):
        return support and all(all(z['contrasts'][k]['passes'] for k in contrasts) for z in focal)
    spelling_wins=clears('SPELL_minus_WIDTH','SPELL_minus_WHOLE')
    direction_wins=clears('NORMAL_minus_SPELL','NORMAL_minus_SWAP')
    status=('UNASSESSABLE' if not support else 'DIRECTION_ADDS' if direction_wins else
            'PRODUCTIVE_SPELLING' if spelling_wins else 'OPEN')
    return dict(outcome='UNSEEN_PIECE_CUT_'+status,
                decision=dict(status=status,spelling_wins=spelling_wins,direction_wins=direction_wins),
                views=views,source_policy_counts=policy['statuses'])


def qualify():
    known.qualify()
    lines=[('a','bba','abaab'),('aaa','bba','bbaa'),('ab','baa','babb')]
    rows=[dict(word=w,role=0,locus=i,i=j) for i,line in enumerate(lines) for j,w in enumerate(line)]
    target='aaaa'
    for audit in (False,True):
        model=orientation.OrientationLaw(rows,audit)
        weights=cut_laws(target,model,spelling_mass(model,audit))
        assert set(weights[0])=={1,2,3} and all(set(z)=={1,2,3} for z in weights)
        assert weights[2][2]==weights[1][2]/2
        p,h=assess(weights,2)
        assert len(p)==len(h)==len(LAWS)
        for m in range(len(LAWS)):
            assert abs(fsum(2**assess(weights,j)[0][m] for j in (1,2,3))-1.)<1e-12
        fake=[dict(forms={'facs':['aa','aa']},page='p',run='r')]
        picked,counts,digest=query_pairs(fake,'facs',{z['word'] for z in rows},model,lambda:None)
        assert counts['BOTH_UNSEEN']==1 and picked['BOTH_UNSEEN']['p'] and len(digest)==64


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
        assert r['source_policy_counts']['accepted']>=59158
        assert all(sum(p['pairs'] for p in z['panels'].values())>=200 for z in r['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['complete normalized cut posteriors','unseen true-piece handling and width support','held cases and reconciliation',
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
