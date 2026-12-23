"""Current-only proper predictive distributions; no old native entrypoint calls."""
from collections import defaultdict
from hashlib import sha256
import json,subprocess,sys,time
from math import fsum,log
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1505 as prior
from tools import E1506_math as core
base,archive,encode=prior.base,prior.archive,prior.encode
REG='data/metadata/E1506_registration.json';PROTOCOL='experiments/E1506_CURRENT_DISTRIBUTION_PROTOCOL.md';OUT='results/E1506'
SOURCE='results/E1505/producer.json.gz';SHA='6c90e4254171e4a5e674878bf21326eecfec304ca65958431e924328c3a4294d'
LAWS=('DIRECTED','REVERSIBLE','UNIFORM')


def evaluate(saved,audit,budget,checkpoint):
    views={};states=0
    assert sum(len(d['rows']) for d in saved['views'].values())==2257
    assert sum(sum(len(r['states']) for r in d['rows']) for d in saved['views'].values())==17676
    for vi,v in enumerate(base.VIEWS):
        d=saved['views'][v];flags=[f['flags'] for f in d['features']];groups={law:{} for law in LAWS};rows=[];err=0.;observed=defaultdict(lambda:[0]*5)
        assert len({r['source_index'] for r in d['rows']})==len(d['rows'])
        for row in d['rows']:
            budget.check();graph=core.old.Graph(row,flags,audit,budget=budget.check);states+=graph.states;assert states<=2000000
            assert graph.hash==row['graph']['hash'] and graph.states==row['graph']['states']
            assert [d['features'][s]['length'] for s in row['states']]==row['lengths']
            actual=[*core.old.uniform.parts(row['states'],flags,audit),len(row['states'])-1,1]
            assert actual==row['observed'];observed[row['group']]=[a+b for a,b in zip(observed[row['group']],actual,strict=True)]
            fit=d['fits'][str(row['fold'])];matrices=[core.old.matrices(fit['F'][z]) for z in ('A','B')]
            expectations={};norms={}
            for law in LAWS:
                if law=='UNIFORM':dist,z=core.distribution(graph,[[1.]*4 for _ in range(4)],audit,budget);norms[law]=[z]
                else:
                    parts=[core.distribution(graph,T[law],audit,budget) for T in matrices]
                    norms[law]=[z for dist,z in parts]
                    for z,certificate in zip(norms[law],row['partitions'][law],strict=True):err=max(err,abs(z-certificate['log_mass']))
                    dist=core.mix([x[0] for x in parts],[w+x[1] for w,x in zip(row['log_word_class_weights'],parts,strict=True)])
                expected=core.moments(dist);expectations[law]=expected;err=max(err,abs(expected-row['expected_current'][law]));assert err<=1e-10
                g=row['group'];groups[law][g]=core.convolve(groups[law].get(g,{0:0.}),dist,budget)
            record={k:row[k] for k in ('source_index','locus','page','group','fold','graph')};record.update(expectations=expectations,log_masses=norms)
            rows.append(record);checkpoint(dict(view=v,source_index=row['source_index'],group=row['group'],expected_current=expectations,certificate_error=err))
            del graph
        actual=d['observed']['groups'];assert dict(observed)==actual and all(set(xs)==set(actual) for xs in groups.values())
        group_records={};comparison=defaultdict(list)
        for g,obs in sorted(actual.items()):
            logs={law:groups[law][g][obs[2]] for law in LAWS}
            scores=[(logs['DIRECTED']-logs['REVERSIBLE'])/log(2),(logs['DIRECTED']-logs['UNIFORM'])/log(2),(logs['REVERSIBLE']-logs['UNIFORM'])/log(2)]
            comparison[g].append(dict(words=1,values=scores));predictions={}
            for law in LAWS:
                dist=groups[law][g];interval=core.interval(dist);mean=core.moments(dist)
                predictions[law]=dict(log_probability=logs[law],expected=mean,central95=interval,inside95=interval[0]<=obs[2]<=interval[1],distribution=[[c,p] for c,p in dist.items()])
            group_records[g]=dict(observed_current=obs[2],actual_junctions=obs[3],contrasts=scores,predictions=predictions)
        summaries=prior.aggregate_summary(comparison,audit,1506000+10000*vi)
        for j,key in enumerate(prior.METRICS):
            values=[r['contrasts'][j] for r in group_records.values()]
            summaries[key]['negative_groups']=sum(x < -1e-10 for x in values);summaries[key]['zero_groups']=sum(abs(x)<=1e-10 for x in values)
        calibration={}
        for law in LAWS:
            count=sum(r['predictions'][law]['inside95'] for r in group_records.values());mean=fsum(1000*r['predictions'][law]['expected']/r['actual_junctions'] for r in group_records.values())/len(group_records)
            calibration[law]=dict(inside95_groups=count,total_groups=len(group_records),expected_rate=mean,observed_rate=d['observed']['rate'],passes=count/len(group_records)>=.9 and abs(mean-d['observed']['rate'])<=5)
        views[v]=dict(rows=rows,groups=group_records,summaries=summaries,calibration=calibration,maximum_archived_numeric_error=err)
    def wins(metric,sign=1):return all(sign*d['summaries'][metric]['mean']>.1 and sign*d['summaries'][metric]['low' if sign==1 else 'high']>0 for d in views.values())
    winner='DIRECTED' if wins('directed_reversible') and wins('directed_uniform') else 'REVERSIBLE' if wins('directed_reversible',-1) and wins('reversible_uniform') else 'UNIFORM' if wins('directed_uniform',-1) and wins('reversible_uniform',-1) else None
    outcome=winner+('_CURRENT_COMPONENT_SUPPORTED' if all(d['calibration'][winner]['passes'] for d in views.values()) else '_CURRENT_COMPONENT_PREDICTIVE_ONLY') if winner else 'UNRESOLVED'
    return dict(outcome=outcome,winner=winner,views=views,summed_states=states)


def main(audit,preflight):
    checks=core.selfcheck()
    if preflight:print(json.dumps(checks));return
    reg=base.load(REG);assert reg['scientific_checks']==checks and all(base.sha(p)==h for p,h in reg['bindings'].items())
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1506.py','tools/E1506_math.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    phase='auditor' if audit else 'producer';base.write(OUT+f'/{phase}_started.json',dict(freeze_commit=freeze,source=SOURCE,sha256=SHA));start=time.monotonic()
    def check():assert time.monotonic()-start<120,'TIME_CAP'
    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{phase}_progress.jsonl').open('x',encoding='utf8') as progress:
            journal.write(json.dumps(dict(path=SOURCE,sha256=SHA))+'\n');journal.flush();saved=json.loads(archive.read_once(SOURCE,SHA,cap=64*1024**2))
            def checkpoint(row):progress.write(encode(row).decode());progress.flush();assert progress.tell()<16*1024**2
            budget=core.Budget(check);result=evaluate(saved,audit,budget,checkpoint)
        check();maximum=None
        if audit:
            receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={OUT+'/producer.json.gz':base.sha(OUT+'/producer.json.gz')}
            maximum=prior.prior.strict_compare(result,base.readgz(OUT+'/producer.json.gz'))
        raw=encode(result);assert len(raw)<32*1024**2;path=OUT+f'/{phase}.json.gz';base.write(path,result,True)
        receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,outputs={path:base.sha(path)},seconds=time.monotonic()-start,maximum_audit_delta=maximum,polynomial_entries=budget.entries,convolution_work=budget.work)
        base.write(OUT+f'/{phase}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as error:
        base.write(OUT+f'/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--preflight' in sys.argv)
