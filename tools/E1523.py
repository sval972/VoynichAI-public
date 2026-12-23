"""Specified position-state versus frozen neighbor conditional word order."""
from collections import Counter,defaultdict
from hashlib import sha256
from math import fsum,isfinite,log
from pathlib import Path
from random import Random
import gc,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1513 as provenance
from tools import E1480 as labels
from tools import E1523_math as core
from tools.E1519_cost import working_set
from tools.E1520 import compare
old=core.old;base,archive,encode=provenance.base,provenance.archive,provenance.encode
OUT='results/E1523';REG='data/metadata/E1523_registration.json';PROTOCOL='experiments/E1523_POSITION_NEIGHBOR_ORDER_PROTOCOL.md';LAWS=('POSITION','DIRECTED','UNIFORM');METRICS=('position_directed','position_uniform','directed_uniform')


def sources(ph):return provenance.sources(ph)|{labels.META:labels.META_HASH}


def project(geometry,config,meta,v,split,folds,audit,budget):
    features=geometry['features'];assert features==config['features'];flags=[f['flags'] for f in features];assert all(type(f['flags']) is int and 0<=f['flags']<4 and type(f['length']) is int and f['length']>0 for f in features);saved={r['source_index']:r for r in config['rows']};rows=geometry['rows'];seen=set();loci=set()
    assert len(saved)==len(rows)
    keys=('source_index','locus','page','group','fold');joined=sorted([{k:r[k] for k in keys} for r in meta['joins'] if r['view']==v],key=lambda r:r['source_index']);assert joined==sorted([{k:r[k] for k in keys} for r in rows],key=lambda r:r['source_index'])
    for r in rows:
        budget();assert r['source_index'] not in seen and r['locus'] not in loci;seen.add(r['source_index']);loci.add(r['locus']);assert split[r['group']]['split']=='train' and r['page'] in split[r['group']]['pages'] and r['fold']==folds[r['group']]
        s=saved[r['source_index']];assert all(s[k]==r[k] for k in (*keys,'states','lengths','tail_digest'));assert 2<=len(r['states'])<=63 and all(type(i) is int and 0<=i<len(features) for i in r['states']) and r['lengths']==[features[i]['length'] for i in r['states']];assert len(s['log_word_class_weights'])==2 and all(isfinite(x) for x in s['log_word_class_weights'])
    annotations=labels.labels(meta,v,split,folds);fits={f:core.fit(rows,flags,annotations,f,audit) for f in range(5)}
    for f,fit in config['fits'].items():assert all(len(F)==2 and all(len(row)==2 and all(isfinite(x) and x>0 for x in row) for row in F) for F in fit['F'].values())
    return dict(rows=rows,features=features,flags=flags,saved=saved,config_fits=config['fits'],position_fits=fits,fit_support={str(f):{k:d[k] for k in ('groups','folds','tokens','passes')} for f,d in fits.items()})


def summarize(groups,audit,seed):
    sampler=base.reference_bootstrap if audit else base.bootstrap;boots={}
    for j,k in enumerate(METRICS):
        records=[]
        for g,rs in sorted(groups.items()):
            words=sum(r['words'] for r in rs);gain=fsum(r['values'][j] for r in rs);records.append(dict(group=g,glyphs=words,gain_bits=0. if abs(gain)<words*1e-10 else gain))
        boots[k]=sampler(records,seed)
    return boots


def view(data,ledger,audit,seed,budget,checkpoint):
    rows,flags=data['rows'],data['flags'];score_groups=defaultdict(list);observed=defaultdict(lambda:[0,0]);expected={law:defaultdict(list) for law in LAWS};cohorts={law:[defaultdict(lambda:[0,0]) for _ in range(39)] for law in LAWS};hashes={law:[sha256() for _ in range(39)] for law in LAWS};records=[];fits={};max_old_error=0.;part_error=moment_error=row_error=0.
    for f,d in data['position_fits'].items():fits[str(f)]=dict(cells=[[*key,n] for key,n in sorted(d['cells'].items())],base=[[*key,n] for key,n in sorted(d['base'].items())],support=data['fit_support'][str(f)],frozen_neighbor_fit=data['config_fits'][str(f)])
    for ordinal,row in enumerate(rows):
        budget();graph=old.Graph(row,flags,audit,budget=budget);assert graph.hash==ledger[str(row['source_index'])]['hash'] and graph.states==ledger[str(row['source_index'])]['states'];source=data['saved'][row['source_index']];f=row['fold'];Fs=[data['config_fits'][str(f)]['F'][z] for z in ('A','B')]
        directed=[old.Partition(graph,old.matrices(F)['DIRECTED'],audit,budget) for F in Fs];origin=old.mixture(row,source['log_word_class_weights'],directed);priors=origin['class_probabilities'];position=[core.PositionPartition(graph,core.weights(row,z,data['position_fits'][f]),audit,budget) for z in ('A','B')];uniform=old.Partition(graph,[[1.]*4 for _ in range(4)],audit,budget)
        pos,ec=core.relative(row,priors,position);dd,dc=core.relative(row,priors,directed);assert abs(dd-origin['conditional'])<=1e-8;error=abs(dd/log(2)-source['scores']['conditional'][1]);max_old_error=max(error,max_old_error);assert error<=1e-8
        values=[(pos-dd)/log(2),pos/log(2),dd/log(2)];score_groups[row['group']].append(dict(words=len(row['states']),values=values));actual=old.uniform.parts(row['states'],flags,audit)[2];J=len(row['states'])-1;observed[row['group']][0]+=actual;observed[row['group']][1]+=J
        exact={'POSITION':ec,'DIRECTED':dc,'UNIFORM':uniform.expected_current}
        for law,x in exact.items():expected[law][row['group']].append(x)
        states_hashes=[]
        for draw in range(39):
            drawseed=seed+1000+100*ordinal+draw;selection=Random(drawseed).random();z=0 if selection<priors[0] else 1;outs={}
            for law,ps in [('POSITION',position),('DIRECTED',directed),('UNIFORM',[uniform,uniform])]:
                rng=Random(drawseed);assert rng.random()==selection;out=ps[z].draw(rng);assert out[0]==row['states'][0] and out[-1]==row['states'][-1] and Counter(out)==Counter(row['states']) and [data['features'][w]['length'] for w in out]==row['lengths'];C=old.uniform.parts(out,flags,audit)[2];cohorts[law][draw][row['group']][0]+=C;cohorts[law][draw][row['group']][1]+=J;hashes[law][draw].update(encode([row['source_index'],out]));outs[law]=C
            states_hashes.append(dict(seed=drawseed,component=z,current=outs))
        for p in [*position,*directed,uniform]:part_error=max(part_error,p.partition_error);moment_error=max(moment_error,p.moment_error);row_error=max(row_error,p.row_error)
        result={k:row[k] for k in ('source_index','locus','page','group','fold','tail_digest')};result.update(words=len(row['states']),score_values=values,shared_class_probabilities=priors,observed_current=actual,junctions=J,exact_expected_current=exact,graph=ledger[str(row['source_index'])],original_D_score_error=error,conditional_draws=states_hashes);records.append(result);checkpoint(dict(stage='LINE_COMPLETE',**result))
        del graph,position,directed,uniform,p
    actual=fsum(1000*x/J for x,J in observed.values())/len(observed);predictions={}
    for law in LAWS:
        ex={g:fsum(xs) for g,xs in expected[law].items()};point=fsum(1000*ex[g]/observed[g][1] for g in sorted(observed))/len(observed);rates=[]
        for d in cohorts[law]:assert d.keys()==observed.keys() and all(d[g][1]==observed[g][1] for g in d);rates.append(fsum(1000*C/J for C,J in d.values())/len(d))
        low,high=min(rates),max(rates);predictions[law]=dict(exact_expected_rate=point,exact_expected_groups=ex,rates=rates,low=low,high=high,conditional_current_calibrated=low<=actual<=high and abs(point-actual)<=5,groups=[dict(d) for d in cohorts[law]],cohort_hashes=[h.hexdigest() for h in hashes[law]])
    boot=summarize(score_groups,audit,seed);return dict(rows=records,fit_support=data['fit_support'],fits=fits,summaries={k:v['summary'] for k,v in boot.items()},bootstrap=boot,observed=dict(rate=actual,groups=dict(observed)),predictions=predictions,maximum_original_D_error=max_old_error,maximum_partition_error=part_error,maximum_current_error=moment_error,maximum_sampling_error=row_error)


def decision(views):
    def wins(k,sign=1):return all(sign*d['summaries'][k]['mean']>.01 and sign*d['summaries'][k]['low' if sign==1 else 'high']>0 for d in views.values())
    winner='POSITION' if wins('position_directed') and wins('position_uniform') else 'DIRECTED' if wins('position_directed',-1) and wins('directed_uniform') else 'UNIFORM' if wins('position_uniform',-1) and wins('directed_uniform',-1) else None
    return dict(winner=winner,outcome=winner+('_CONDITIONAL_ORDER_SUPPORTED' if all(d['predictions'][winner]['conditional_current_calibrated'] for d in views.values()) else '_PREDICTIVE_ONLY') if winner else 'UNRESOLVED')


def evaluate(read,audit,budget,checkpoint):
    ph='auditor' if audit else 'producer';geometry=read(f'results/E1504/{ph}.json.gz');config=read(provenance.CONFIG);meta=read(labels.META);split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];ready={v:project(geometry['views'][v],config['views'][v],meta,v,split,folds,audit,budget) for v in base.VIEWS};ledgers={};total=0
    assert [(len(d['rows']),sum(len(r['states']) for r in d['rows']),len({r['group'] for r in d['rows']})) for d in ready.values()]==[(682,5000,43),(1575,12676,45)]
    for v,data in ready.items():
        ledgers[v]={}
        for row in data['rows']:
            budget()
            try:g=old.Graph(row,data['flags'],audit,budget=budget)
            except old.StateCap as e:return dict(outcome='UNASSESSABLE_PARTITION_LIMIT',reason=str(e),view=v,source_index=row['source_index'],graph_ledger=ledgers)
            total+=g.states;ledgers[v][str(row['source_index'])]=dict(states=g.states,hash=g.hash,unique_assignments=str(g.unique_assignments));del g
            if total>2000000:return dict(outcome='UNASSESSABLE_PARTITION_LIMIT',reason='TOTAL_STATE_CAP',graph_ledger=ledgers)
        checkpoint(dict(stage='GRAPHS_COMPLETE',view=v,rows=len(data['rows']),summed_states=total,fit_support=data['fit_support']))
    if not all(d['passes'] for v in ready.values() for d in v['position_fits'].values()):return dict(outcome='UNASSESSABLE_FIT_SUPPORT',fit_support={v:d['fit_support'] for v,d in ready.items()},graph_ledger=ledgers)
    views={v:view(data,ledgers[v],audit,1523000+10000*i,budget,lambda row:checkpoint(row|dict(view=v))) for i,(v,data) in enumerate(ready.items())};return dict(views=views,graph_ledger=ledgers,summed_states=total,**decision(views))


def selfcheck(audit):
    checks=core.selfcheck(audit)
    for winner in LAWS:
        values={'position_directed':1 if winner=='POSITION' else -1,'position_uniform':1 if winner=='POSITION' else -1,'directed_uniform':1 if winner=='DIRECTED' else -1};d=dict(summaries={k:dict(mean=v,low=v,high=v) for k,v in values.items()},predictions={law:dict(conditional_current_calibrated=True) for law in LAWS});assert decision({'a':d,'b':d})['winner']==winner
    flags=[0,1,2,3,0];rows=[dict(source_index=i,locus=f'owned.{i}',page='owned',group=str(i//2),fold=(i//2)%5,states=[0,1,2,3,4],lengths=[2]*5,tail_digest='0'*64) for i in range(20)];annotations={str(i):'A' if i%2 else 'B' for i in range(10)};Fs=[[[1.7,.6],[.5,1.4]],[[1.2,.85],[.8,1.1]]];W=[log(.3),log(.7)];outputs=[]
    for aa in (False,True):
        saved={};ledger={}
        for r in rows:
            g=old.Graph(r,flags,aa);ps=[old.Partition(g,old.matrices(F)['DIRECTED'],aa) for F in Fs];d=old.mixture(r,W,ps);saved[r['source_index']]=dict(log_word_class_weights=W,scores={'conditional':[0.,d['conditional']/log(2),0.]});ledger[str(r['source_index'])]=dict(states=g.states,hash=g.hash,unique_assignments=str(g.unique_assignments))
        fits={f:core.fit(rows,flags,annotations,f,aa) for f in range(5)};data=dict(rows=rows,flags=flags,features=[dict(length=2,flags=s) for s in flags],saved=saved,config_fits={str(f):dict(F=dict(zip(('A','B'),Fs))) for f in range(5)},position_fits=fits,fit_support={str(f):{k:d[k] for k in ('groups','folds','tokens','passes')} for f,d in fits.items()})
        outputs.append(view(data,ledger,aa,1523000,lambda:None,lambda x:None))
    assert compare(outputs[0],outputs[1])[0]<1e-8;compare(outputs[0],json.loads(encode(outputs[0])))
    badmeta=dict(passes=True,joins=[dict(group='x',page='x',fold=0,source_index=0,locus='x.1',view='ZL_EVA')])
    try:labels.labels(badmeta,'ZL_EVA',{'x':dict(split='validation',pages=['x'])},{'x':0})
    except AssertionError:pass
    else:raise AssertionError('protected metadata role accepted')
    return checks|dict(threeway_joint_winner_logic=True,owned_full_pipeline_replay=True,json_identity_roundtrip=True,protected_metadata_refused=True)


def main(audit,preflight):
    checks=selfcheck(audit)
    if preflight:print(json.dumps(checks,sort_keys=True));return
    ph='auditor' if audit else 'producer';reg=base.load(REG);allowed=sources(ph);assert reg['sources'][ph]==allowed and reg['scientific_checks']==checks and all(base.sha(p)==h for p,h in reg['bindings'].items())
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1523.py','tools/E1523_math.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=allowed));start=time.monotonic();consumed=[];peak=0
    def budget():
        nonlocal peak
        assert time.monotonic()-start<600,'TIME_CAP';size=working_set();peak=max(peak,size);assert size<1024**3,'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(path):
                budget();assert path in allowed and path not in consumed;consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=allowed[path]))+'\n');journal.flush()
                if path.endswith('.gz'):raw=archive.read_once(path,allowed[path],cap=8*1024**2)
                else:raw=(ROOT/path).read_bytes();assert len(raw)<8*1024**2 and sha256(raw).hexdigest()==allowed[path]
                return json.loads(raw)
            def checkpoint(row):progress.write(encode(row).decode());progress.flush();assert progress.tell()<32*1024**2
            result=evaluate(read,audit,budget,checkpoint)
        assert set(consumed)==set(allowed);budget();maximum=None
        if audit:
            path=OUT+'/producer.json.gz';receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={path:base.sha(path)};maximum=compare(result,base.readgz(path))
        assert len(encode(result))<64*1024**2;output=OUT+f'/{ph}.json.gz';base.write(output,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],winner=result.get('winner'),freeze_commit=freeze,sources_consumed=consumed,outputs={output:base.sha(output)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--preflight' in sys.argv)
