"""Previous-word spelling memory with invariant marginals and full length process."""
from collections import Counter,defaultdict
from hashlib import sha256
import json
from math import comb,fsum,log
from pathlib import Path
from random import Random
import subprocess
import sys
import time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1491 as prior
from tools import E1498_math as mathcore
base,archive,encode=prior.base,prior.archive,prior.encode
OUT,REG='results/E1498','data/metadata/E1498_registration.json'
PROTOCOL='experiments/E1498_STATIONARY_WORD_TRANSITION_PROTOCOL.md'
LAWS=('BASE','WORD','LENGTH')
METRICS=('word_length','word_base','length_base')
sources=prior.prior.sources


def prepare(frame,annotations,audit):
    support,prepared=prior.prior.prepare(frame,annotations,audit)
    for fold,data in prepared.items():
        groups=data['groups'];pairs={};identities={};pair_support={}
        for z in ('A','B'):
            records=[r for r in frame if r['fold']!=fold and r['group'] in groups[z]]
            entries=[];words_counter=Counter()
            for row in reversed(records) if audit else records:
                tail=row['line'].split(' ')[1:];words_counter.update(tail)
                entries.extend((row['source_index'],j,tail[j-1],tail[j]) for j in range(1,len(tail)))
            assert words_counter==data['classes'][z]
            entries.sort(key=lambda e:(e[0],e[1]))
            pairs[z]=[[a,b] for _,_,a,b in entries];identities[z]=[[i,j] for i,j,_,_ in entries]
            pair_support[z]=dict(pairs=len(entries),groups=len(groups[z]),passes=len(entries)>=100)
        data.update(class_pairs=pairs,class_pair_identities=identities,pair_support=pair_support)
        support['passes']=support['passes'] and all(p['passes'] for p in pair_support.values())
    support['transition_fitting']={str(f):d['pair_support'] for f,d in prepared.items()}
    return support,prepared


def moments(words):
    repeats,variants=mathcore.pair.observed_moments(words)
    close=0;cells=[0]*4
    for a,b in zip(words,words[1:]):
        close+=len(a)==len(b) and sum(x!=y for x,y in zip(a,b))<=1
        cells[2*int(a.endswith('y'))+int(b.startswith('q'))]+=1
    return [repeats,variants,comb(len(words),2),int(close>=2),1,*cells]


def rates(groups):
    output=[]
    for i in range(4):
        values=[]
        for v in groups.values():
            if i<2:values.append(1000*v[i]/v[2])
            elif i==2:values.append(1000*v[3]/v[4])
            else:
                n=sum(v[5:]);ny=v[7]+v[8];nq=v[6]+v[8]
                values.append(1000*(v[8]/n-(ny/n)*(nq/n)))
        output.append(fsum(values)/len(values))
    return output


def summarize(groups,audit,seed):
    old=prior.prior.summarize(groups,audit,seed)
    return {new:old[key] for new,key in zip(METRICS,prior.prior.METRICS,strict=True)}


def view(support,prepared,audit,seed,budget,checkpoint):
    strata={s:defaultdict(list) for s in ('all','novel')};rows=[];fits={}
    observed=defaultdict(lambda:[0]*9);cohorts={law:[defaultdict(lambda:[0]*9) for _ in range(39)] for law in LAWS}
    hashes={law:[sha256() for _ in range(39)] for law in LAWS}
    for fold,data in prepared.items():
        budget();parameters=[];certificates={}
        for z in ('A','B'):
            checkpoint(dict(fold=fold,component=z,status='BEFORE_WORD_TRANSITION_FIT'))
            b=prior.prior.ProfileLaw(data['counts'],data['classes'][z],sorted(base.ALPHABET),audit)
            kernel=mathcore.Kernel(b,audit)
            weights,certificate=mathcore.pair.fit_weights(data['class_pairs'][z],kernel,3)
            checkpoint(dict(fold=fold,component=z,status='TRANSITION_FIT_COMPLETE',optimizer=certificate,
                pair_digest=sha256(encode(data['class_pairs'][z])).hexdigest()))
            budget();lengths=mathcore.FixedLength(b,128,audit)
            parameters.append(dict(base=b,kernel=kernel,weights=weights,lengths=lengths))
            certificates[z]=dict(optimizer=certificate,pair_digest=sha256(encode(data['class_pairs'][z])).hexdigest(),
                pair_identities=data['class_pair_identities'][z],length_mass_relative_error=lengths.error,
                length_masses=lengths.masses,conditional_row_error=0.)
        p=float(data['probability']);log_priors=[log(p),log(1-p)]
        fits[str(fold)]=dict(components=certificates,prior_exact=str(data['probability']),fitting_groups=data['groups'],
            count_digest=sha256(encode(data['counts'])).hexdigest(),class_digests={z:sha256(encode(c)).hexdigest() for z,c in data['classes'].items()})
        for row,words in data['targets']:
            budget();assert max(map(len,words))<=128
            prefixes={law:mathcore.prefixes(words,parameters,log_priors,law,audit) for law in LAWS}
            novelty=[w not in data['counts'] for w in words];gains=[]
            for k in range(len(words)):
                b=prefixes['BASE'][k+1]-prefixes['BASE'][k];w=prefixes['WORD'][k+1]-prefixes['WORD'][k];l=prefixes['LENGTH'][k+1]-prefixes['LENGTH'][k]
                values=[(w-l)/prior.prior.LN2,(w-b)/prior.prior.LN2,(l-b)/prior.prior.LN2]
                assert abs(values[0]+values[2]-values[1])<1e-10
                gains.append(values);strata['all'][row['group']].append(values)
                if novelty[k]:strata['novel'][row['group']].append(values)
            assert max(map(abs,gains[0]))<1e-10
            observed[row['group']]=[a+b for a,b in zip(observed[row['group']],moments(words),strict=True)]
            rows.append({k:row[k] for k in ('source_index','locus','page','group','fold')}|
                dict(novel=novelty,scores=gains,word_digest=sha256(encode(words)).hexdigest()))
        for draw in range(39):
            rng=Random(seed+1000*fold+draw)
            for row,words in data['targets']:
                budget();z=0 if rng.random()<p else 1;seeds=[rng.getrandbits(64) for _ in words]
                outputs={law:mathcore.draw_tail(seeds,parameters[z],law) for law in LAWS}
                assert list(map(len,outputs['WORD']))==list(map(len,outputs['LENGTH']))
                for law,output in outputs.items():
                    assert len(output)==len(words)
                    cohorts[law][draw][row['group']]=[a+b for a,b in zip(cohorts[law][draw][row['group']],moments(output),strict=True)]
                    hashes[law][draw].update(encode([row['source_index'],output]))
            checkpoint(dict(fold=fold,draw=draw,status='FOLD_DRAW_COMPLETE',
                cumulative_hashes={law:hashes[law][draw].hexdigest() for law in LAWS},
                cumulative_group_counts={law:dict(cohorts[law][draw]) for law in LAWS}))
        for z,params in zip(('A','B'),parameters,strict=True):certificates[z]['conditional_row_error']=params['lengths'].row_error
        checkpoint(dict(fold=fold,fit=fits[str(fold)],hashes={law:[h.hexdigest() for h in hs] for law,hs in hashes.items()}))
    actual=rates(observed);predictions={}
    for law,draws in cohorts.items():
        for d in draws:
            assert set(d)==set(observed) and all(d[g][2]==observed[g][2] and d[g][4]==observed[g][4] and sum(d[g][5:])==sum(observed[g][5:]) for g in d)
        rr=[rates(d) for d in draws];means=[fsum(r[i] for r in rr)/39 for i in range(4)]
        low=[min(r[i] for r in rr) for i in range(4)];high=[max(r[i] for r in rr) for i in range(4)]
        calibrated=all(low[i]<=actual[i]<=high[i] and abs(actual[i]-means[i])<=(2,2,10,5)[i] for i in range(4))
        predictions[law]=dict(rates=rr,means=means,low=low,high=high,calibrated=calibrated,groups=[dict(d) for d in draws],hashes=[h.hexdigest() for h in hashes[law]])
    return dict(support=support,rows=sorted(rows,key=lambda r:r['source_index']),fits=fits,
        summaries={s:summarize(gs,audit,seed) for s,gs in strata.items()},observed=dict(rates=actual,groups=dict(observed)),predictions=predictions)


def decision(views):
    def wins(metric,sign=1):return all(sign*d['summaries'][s][metric]['mean']>.01 and sign*d['summaries'][s][metric]['low' if sign==1 else 'high']>0 for d in views.values() for s in ('all','novel'))
    winner='WORD' if wins('word_length') and wins('word_base') else 'LENGTH' if wins('word_length',-1) and wins('length_base') else 'BASE' if wins('word_base',-1) and wins('length_base',-1) else None
    return dict(winner=winner,outcome=winner+('_SUPPORTED' if all(v['predictions'][winner]['calibrated'] for v in views.values()) else '_PREDICTIVE_ONLY') if winner else 'UNRESOLVED')


def evaluate(read,audit,budget,checkpoint):
    meta=read(prior.prior.META);split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];ready={}
    for v in base.VIEWS:
        frame=read(f'results/E1165/v1/{v}/frame.json.gz');base.validate_frame(frame,split,folds,base.ALPHABET)
        keys=('source_index','locus','page','group','fold')
        assert sorted([{k:r[k] for k in keys} for r in meta['joins'] if r['view']==v],key=lambda r:r['source_index'])==sorted([{k:r[k] for k in keys} for r in frame],key=lambda r:r['source_index'])
        ready[v]=prepare(frame,prior.prior.labels(meta,v,split,folds),audit)
    if not all(d[0]['passes'] for d in ready.values()):return dict(outcome='UNASSESSABLE_SUPPORT',support={v:d[0] for v,d in ready.items()})
    views={v:view(*d,audit,1498000+10000*i,budget,lambda row:checkpoint(dict(view=v,**row))) for i,(v,d) in enumerate(ready.items())}
    return dict(views=views,**decision(views))


def selfcheck(audit):
    checks=mathcore.selfcheck(audit)
    assert moments(['qy','qy','qy'])==[3,0,3,1,1,0,0,0,2]
    g={'owned':moments(['qy','qy','qy'])};assert rates(g)==[1000.,0.,1000.,0.]
    positive=[a+b for a,b in zip(moments(['ay','qa']),moments(['ad','da']),strict=True)]
    assert rates({'owned':positive})==[0.,0.,0.,250.]
    return checks|dict(joint_pair_multi_and_boundary_measurements=True)


def main(audit,preflight):
    checks=selfcheck(audit);reg=base.load(REG);phase='auditor' if audit else 'producer';allowed=reg['sources'][phase]
    assert allowed==sources()[phase] and checks==reg['scientific_checks']
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    if preflight:print(phase+': stationary word/length-process probability checks pass; no native reads');return
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1]
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,'tools/E1498.py','tools/E1498_math.py',PROTOCOL):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{phase}_started.json',dict(sources=allowed,freeze_commit=freeze))
    start=time.monotonic();consumed=[]
    def budget():assert time.monotonic()-start<600
    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{phase}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(path):
                budget();assert path in allowed and path not in consumed
                journal.write(json.dumps(dict(path=path,sha256=allowed[path]))+'\n');journal.flush();consumed.append(path)
                if path.endswith('.gz'):raw=archive.read_once(path,allowed[path],cap=4*1024**2)
                else:
                    raw=(ROOT/path).read_bytes();assert len(raw)<8*1024**2 and sha256(raw).hexdigest()==allowed[path]
                return json.loads(raw)
            def checkpoint(row):
                progress.write(encode(row).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(read,audit,budget,checkpoint)
        assert set(consumed)==set(allowed);budget();maximum=None
        if audit:
            path=OUT+'/producer.json.gz';receipt=base.load(OUT+'/producer_complete.json')
            assert receipt['freeze_commit']==freeze and receipt['outputs']=={path:base.sha(path)}
            maximum=prior.strict_compare(result,base.readgz(path))
        raw=encode(result);assert len(raw)<64*1024**2
        output=OUT+f'/{phase}.json.gz';base.write(output,result,True)
        receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],winner=result.get('winner'),freeze_commit=freeze,
            sources_consumed=consumed,outputs={output:base.sha(output)},archive_bytes=len(raw),seconds=time.monotonic()-start,maximum_audit_delta=maximum)
        base.write(OUT+f'/{phase}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as error:
        base.write(OUT+f'/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--preflight' in sys.argv)
