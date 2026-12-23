"""Split the supplied-familiarity adjacency gap by its endpoint labels."""
from collections import defaultdict
from hashlib import sha256
from math import fsum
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
from tools import E1885 as line, E1886 as labels_model

base,page,edits,aligned,encode = line.base,line.page,line.edits,line.aligned,line.encode
spelling,effects,roles,mix = line.spelling,line.effects,line.roles,line.mix
SOURCE = line.SOURCE
OUT = 'results/E1889'
REG = 'data/metadata/E1889_registration.json'
PROTOCOL = 'experiments/E1889_ADJACENCY_BY_ENDPOINT_FAMILIARITY_PROTOCOL.md'
CODE = 'tools/E1889.py'
LAWS = ('LABEL_MIX','LABEL_BASE')
STRATA = ('FAMILIAR_ONLY','ANY_NOVEL')
fixture = line.fixture


def edge_groups(geo,labels):
    groups = defaultdict(lambda: [[],[]])
    for _,lines in spelling.blocks(geo):
        for _,ids in lines:
            for i,j in zip(ids,ids[1:]):
                assert geo[i]['index']+1==geo[j]['index']
                assert geo[i]['group']==geo[j]['group']
                groups[geo[i]['group']][int(labels[i] or labels[j])].append((i,j))
    return dict(groups)


def edits_by_group(groups,words,audit):
    return {g:[sum(spelling.one_edit(words[i],words[j],audit) for i,j in edges)
               for edges in panels] for g,panels in groups.items()}


def rate(counts,denominators,panel):
    values = [counts[g][panel]/d[panel] for g,d in denominators.items() if d[panel]]
    return fsum(values)/len(values) if values else None


def contribute(counts,denominators,panel):
    values = [counts[g][panel]/sum(d) for g,d in denominators.items()]
    return fsum(values)/len(values) if values else None


def generate(geo,words,labels,states,audit,budget,checkpoint,seed,view):
    groups = edge_groups(geo,labels)
    den = {g:list(map(len,z)) for g,z in groups.items()}
    obs = edits_by_group(groups,words,audit)
    cohorts = {name:[] for name in LAWS}
    for j in range(spelling.REPLICATES):
        for m,name in enumerate(LAWS):
            rng = Random(seed+j)
            output = []
            for i,(r,n) in enumerate(zip(geo,labels,strict=True)):
                if i%1000==0:
                    budget()
                state = states[r['fold']]
                w = state.sample(r['width'],n,m,rng)
                assert len(w)==r['width'] and (w not in state.stock)==n
                output.append(w)
            counts = edits_by_group(groups,output,audit)
            cohorts[name].append(dict(sha=sha256(encode(output)).hexdigest(),counts=counts))
        checkpoint(dict(view=view,replicate=j+1))
    panels = {}
    for k,panel in enumerate(STRATA):
        observed = rate(obs,den,k)
        n = sum(z[k] for z in den.values())
        ng = sum(z[k]>0 for z in den.values())
        supported = ng>=20 and n>=200
        models = {}
        for m,(name,sims) in enumerate(cohorts.items()):
            counts = [z['counts'] for z in sims]
            if not ng:
                models[name] = dict(deficit=False)
                continue
            points = [rate(z,den,k) for z in counts]
            contributions = [contribute(z,den,k) for z in counts]
            differences = {g:(obs[g][k]-fsum(z[g][k] for z in counts)/len(counts))/d[k]
                           for g,d in den.items() if d[k]}
            grouped = effects.effect(differences,seed+100+4*k+m,audit)[0] if ng>=2 else None
            mid,upper = median(points),max(points)
            deficit = (supported and observed>upper and observed-mid>.005 and
                       grouped['range'][0]>0 and grouped['deletion'][0]>0)
            models[name] = dict(low=min(points),median=mid,high=upper,deficit=deficit,
                grouped_gap=grouped,average_contribution=fsum(contributions)/len(contributions))
        panels[panel] = dict(groups=ng,edges=n,support=supported,observed=observed,
            observed_contribution=contribute(obs,den,k),models=models)
    pooled = fsum(sum(obs[g])/sum(d) for g,d in den.items())/len(den) if den else None
    if pooled is not None:
        assert abs(fsum(z['observed_contribution'] for z in panels.values())-pooled)<1e-12
    return dict(pooled_observed=pooled,panels=panels,counts=dict(denominators=den,observed=obs),
                simulations=cohorts)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for vi,(v,source) in enumerate(entries.items()):
        rows = spelling.project(source,audit,budget)
        geo = [dict(locus=r['locus'],page=r['page'],group=r['group'],fold=r['fold'],role=r['role'],
                    width=len(r['word']),index=r['i']) for r in rows]
        states,training = {},{}
        words,labels = [None]*len(rows),[None]*len(rows)
        disagreement, failures = 0,[]
        for held in sorted({r['fold'] for r in rows}):
            budget()
            train = [r for r in rows if r['fold']!=held]
            ids = [i for i,r in enumerate(rows) if r['fold']==held]
            assert not ({r['group'] for r in train}&{rows[i]['group'] for i in ids})
            tuning = roles.tune(train,audit,budget)
            model = mix.MixtureLaw(train,audit)
            vocab = {w for z in source.values() if z['fold']!=held for w in z['tokens']}
            state = states[held] = labels_model.Conditioned(model,tuning[2]['weight'],vocab)
            contexts = {}
            for i in ids:
                r = rows[i]
                words[i] = model.shared.convert(r['word'])
                novel = labels[i] = words[i] not in state.stock
                disagreement += novel!=r['novel']
                key = len(words[i]),novel
                if key not in contexts:
                    contexts[key] = [state.event(*key,m) for m in (0,1)]
            for (width,novel),probs in sorted(contexts.items()):
                if (novel and min(probs)<.001) or (not novel and min(probs)<=0):
                    failures.append(dict(fold=held,width=width,novel=novel,mass=probs))
            training[str(held)] = dict(tuning=tuning,query=len(ids),event_masses=[
                dict(width=w,novel=n,mass=p) for (w,n),p in sorted(contexts.items())])
            checkpoint(dict(view=v,fold=held,query=len(ids),gates=len(failures)))
        assert all(w is not None for w in words) and all(n is not None for n in labels)
        gen = generate(geo,words,labels,states,audit,budget,checkpoint,1886040+100*vi,v) if not failures and not disagreement else None
        support = bool(gen and all(z['support'] for z in gen['panels'].values()))
        views[v] = dict(support=support,training=training,generation=gen,
                        gate_failures=failures,label_disagreement=disagreement,
                        geometry_sha=sha256(encode(geo)).hexdigest())
    supported = all(z['support'] for z in views.values())
    persistent = [k for k in STRATA if supported and all(
        z['generation']['panels'][k]['models'][m]['deficit'] for z in views.values() for m in LAWS)]
    status = 'UNASSESSABLE' if not supported else 'UNFAMILIAR_ENDPOINT_DEFICIT' if 'ANY_NOVEL' in persistent else 'OPEN'
    return dict(outcome='ADJACENCY_ENDPOINT_'+status,decision=dict(status=status,persistent=persistent),
                views=views,source_policy_counts=policy)


def qualify():
    labels_model.qualify()
    geo = [dict(page='p',locus='l',index=i,group='g') for i in range(4)]
    words = [(0,),(1,),(1,2),(2,0)]
    groups = edge_groups(geo,[False,False,True,False])
    assert groups=={'g':[[(0,1)],[(1,2),(2,3)]]}
    for audit in (False,True):
        c=edits_by_group(groups,words,audit)
        assert c=={'g':[1,1]}
        assert rate(c,{'g':[1,2]},1)==.5 and contribute(c,{'g':[1,2]},1)==1/3


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<300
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
        assert len(encode(result)) <= 16*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as f:
            for r,split,folds in fixture():
                f.write(encode(r))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        r = base.readgz(out+'/producer.json.gz')
        assert len(r['views'])==2
        for name,p in r['views'].items():
            assert sum(x['query'] for x in p['training'].values())>=(5000 if name.startswith('ZL') else 12676)
            assert p['support'] and len(p['generation']['simulations']['LABEL_MIX'])==spelling.REPLICATES
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact familiar mass and novel complement','stratified adjacency counts and common denominators','matched label-preserving cohorts','both full-size invented phases']))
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
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
