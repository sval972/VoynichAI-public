"""Closed wholeword loops test homogeneous reversible kernels with arbitrary boundaries."""
from collections import Counter,defaultdict
from fractions import Fraction
from hashlib import sha256
import json,subprocess,sys,time
from math import fsum,isfinite,log
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1491 as prior
from tools import E1511 as comparison
from tools import E1513_math as core
base,archive,encode=prior.base,prior.archive,prior.encode
OUT='results/E1513';REG='data/metadata/E1513_registration.json';PROTOCOL='experiments/E1513_CLOSED_WORD_LOOP_PROTOCOL.md'
GEOMETRY={'producer':'a53e78e0ac2555ac21fd8c67f484cafe2f6b63617d7c756acfc2976e6a7d0de4','auditor':'35669f09db17fb6e8ba3af6de14d651e60c826009bd94c71920c08741942a53e'}
CONFIG='results/E1505/producer.json.gz';CONFIG_SHA='6c90e4254171e4a5e674878bf21326eecfec304ca65958431e924328c3a4294d'
def sources(ph):return {f'results/E1504/{ph}.json.gz':GEOMETRY[ph],CONFIG:CONFIG_SHA}


def project(geometry,config,split,folds,budget,checkpoint):
    features=geometry['features'];assert features==config['features'];digests=[f['word_digest'] for f in features];flags=[f['flags'] for f in features];assert len(set(digests))==len(digests) and all(type(f['length']) is int and f['length']>0 and type(f['flags']) is int and 0<=f['flags']<4 for f in features)
    saved={r['source_index']:r for r in config['rows']};assert len(saved)==len(config['rows'])==len(geometry['rows']);rows=[];groups=defaultdict(lambda:[0]*6);loci=set();ids=set();nonzero=0
    for r in geometry['rows']:
        budget();assert r['source_index'] not in ids and r['locus'] not in loci;ids.add(r['source_index']);loci.add(r['locus']);assert split[r['group']]['split']=='train' and r['page'] in split[r['group']]['pages'] and folds[r['group']]==r['fold'] and r['locus'].split('.')[0]==r['page']
        old=saved[r['source_index']];assert all(old[k]==r[k] for k in ('source_index','locus','page','group','fold','states','lengths','tail_digest'));assert 2<=len(r['states'])<=63 and all(type(i) is int and 0<=i<len(features) for i in r['states']) and [features[i]['length'] for i in r['states']]==r['lengths'];assert len(old['log_word_class_weights'])==2 and all(isfinite(x) for x in old['log_word_class_weights'])
        anchor,spans,short=core.selection(r['states'],digests);loops=[]
        for a,b in spans:
            C=core.current(r['states'],a,b,flags);nonzero+=C!=0;loops.append(dict(positions=[a,b],current=C,junctions=b-a,word_sequence_digest=sha256(encode(r['states'][a:b+1])).hexdigest()))
        g=groups[r['group']];g[0]+=sum(x['current'] for x in loops);g[1]+=sum(x['junctions'] for x in loops);g[2]+=len(loops);g[3]+=sum(x['current']!=0 for x in loops);g[4]+=len(r['states'])-1;g[5]+=1
        result={k:r[k] for k in ('source_index','locus','page','group','fold','tail_digest')};result.update(anchor_id=anchor,anchor_digest=None if anchor is None else digests[anchor],short_segments=short,loops=loops);rows.append(result);checkpoint(dict(status='LOOPS_SELECTED',**result))
    support=dict(lines=len(rows),tail_words=sum(len(r['states']) for r in geometry['rows']),groups=len(groups),selected_loops=sum(v[2] for v in groups.values()),nonzero_loops=nonzero,effective_groups=sum(v[0]!=0 for v in groups.values()),selected_junctions=sum(v[1] for v in groups.values()),original_junctions=sum(v[4] for v in groups.values()))
    support['passes']=support['nonzero_loops']>=10 and support['effective_groups']>=8
    return dict(rows=rows,groups=dict(groups),support=support),dict(geometry={r['source_index']:r for r in geometry['rows']},config=saved,fits=config['fits'],flags=flags)


def view(data,parameters,audit,budget,checkpoint):
    groups=data['groups'];weights=[r[0] for g,r in sorted(groups.items())];S=sum(weights);J=data['support']['selected_junctions'];distribution=core.flip_distribution(weights,audit);mass=2**len(weights);upper=Fraction(sum(n for s,n in distribution.items() if s>=S),mass);lower=Fraction(sum(n for s,n in distribution.items() if s<=S),mass);rate=Fraction(1000*S,J);gains=[];rows=[];error=0.;coefficients={}
    for f,fit in parameters['fits'].items():
        coefficients[f]={z:log(F[1][1])+log(F[0][0])-log(F[1][0])-log(F[0][1]) for z,F in fit['F'].items()}
    for row in data['rows']:
        budget();source=parameters['geometry'][row['source_index']];config=parameters['config'][row['source_index']];Fs=[parameters['fits'][str(row['fold'])]['F'][z] for z in ('A','B')];loops=[]
        for loop in row['loops']:
            forecast=core.forecast(source['states'],*loop['positions'],parameters['flags'],Fs,config['log_word_class_weights'],audit);error=max(error,forecast['analytic_direct_error']);gains.append(forecast['gain_bits']);loops.append(loop|dict(directed_forecast=forecast))
        rows.append(row|dict(loops=loops))
    checkpoint(dict(status='EXACT_REFERENCE_AND_FORECAST_COMPLETE',observed_integer_current=S,selected_junctions=J,rate_exact=str(rate),upper_exact=str(upper)))
    return data|dict(rows=rows,observed_integer_current=S,rate=float(rate),rate_exact=str(rate),groupflip_distribution=[[s,n] for s,n in distribution.items()],groupflip_mass=str(mass),upper_exact=str(upper),lower_exact=str(lower),upper=float(upper),lower=float(lower),directed_forecast=dict(mean_gain_bits_per_selected_loop=fsum(gains)/len(gains),sum_gain_bits=fsum(gains),maximum_identity_error=error,coefficients=coefficients))


def evaluate(read,audit,budget,checkpoint):
    ph='auditor' if audit else 'producer';geometry=read(f'results/E1504/{ph}.json.gz');config=read(CONFIG);split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];ready={};parameters={}
    assert set(geometry['views'])==set(config['views'])==set(base.VIEWS)
    for v in base.VIEWS:ready[v],parameters[v]=project(geometry['views'][v],config['views'][v],split,folds,budget,lambda r:checkpoint(dict(view=v,**r)))
    assert sum(d['support']['lines'] for d in ready.values())==2257 and sum(d['support']['tail_words'] for d in ready.values())==17676
    if not all(d['support']['passes'] for d in ready.values()):return dict(outcome='UNASSESSABLE_LOOP_SUPPORT',views=ready)
    views={v:view(d,parameters[v],audit,budget,lambda r:checkpoint(dict(view=v,**r))) for v,d in ready.items()};positive=all(Fraction(d['rate_exact'])>5 and Fraction(d['upper_exact'])<=Fraction(1,100) for d in views.values());negative=all(Fraction(d['rate_exact'])< -5 and Fraction(d['lower_exact'])<=Fraction(1,100) for d in views.values())
    return dict(outcome='REVERSIBLE_CLOSED_LOOP_CONSTRAINT' if positive else 'REVERSE_CLOSED_LOOP_CONSTRAINT' if negative else 'UNRESOLVED',views=views)


def selfcheck(audit):
    checks=core.selfcheck(audit);features=[dict(word_digest=sha256(str(i).encode()).hexdigest(),length=2,flags=f) for i,f in enumerate((0,2,3))];row=dict(source_index=0,locus='f8r.1',page='f8r',group='owned',fold=0,states=[0,1,2,0],lengths=[2]*4,tail_digest='owned');geometry=dict(features=features,rows=[row]);config=dict(features=features,rows=[row|dict(log_word_class_weights=[-3.,-4.])],fits={'0':dict(F={z:[[1.7,.6],[.5,1.4]] for z in ('A','B')})});split={'owned':dict(split='train',pages=['f8r'])};folds={'owned':0};d,p=project(geometry,config,split,folds,lambda:None,lambda r:None);assert d['support']['selected_loops']==1 and not d['support']['passes'];out=view(d,p,audit,lambda:None,lambda r:None);comparison.compare(out,json.loads(encode(out)))
    bad=json.loads(json.dumps(config));bad['rows'][0]['tail_digest']='bad'
    try:project(geometry,bad,split,folds,lambda:None,lambda r:None)
    except AssertionError:pass
    else:raise AssertionError('config identity mismatch accepted')
    bad=json.loads(json.dumps(config));bad['features'][0]['flags']=1
    try:project(geometry,bad,split,folds,lambda:None,lambda r:None)
    except AssertionError:pass
    else:raise AssertionError('feature mismatch accepted')
    try:project(geometry,config,{'owned':dict(split='validation',pages=['f8r'])},folds,lambda:None,lambda r:None)
    except AssertionError:pass
    else:raise AssertionError('protected role accepted')
    return checks|dict(geometry_config_join_refused=True,protected_role_refused=True,owned_pipeline_roundtrip=True,support_gate=True)


def main(audit,preflight):
    checks=selfcheck(audit)
    if preflight:print(json.dumps(checks));return
    ph='auditor' if audit else 'producer';reg=base.load(REG);allowed=sources(ph);assert reg['sources'][ph]==allowed and checks==reg['scientific_checks'] and all(base.sha(p)==h for p,h in reg['bindings'].items());assert base.load('results/E1504/auditor_complete.json')['status']=='AUDIT_PASS'
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1513.py','tools/E1513_math.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=allowed));start=time.monotonic();consumed=[]
    def budget():assert time.monotonic()-start<120,'TIME_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(path):
                assert path in allowed and path not in consumed;consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=allowed[path]))+'\n');journal.flush();budget();return json.loads(archive.read_once(path,allowed[path],cap=8*1024**2))
            def checkpoint(row):progress.write(encode(row).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(read,audit,budget,checkpoint)
        assert set(consumed)==set(allowed);budget();maximum=None
        if audit:
            receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={OUT+'/producer.json.gz':base.sha(OUT+'/producer.json.gz')};maximum=comparison.compare(result,base.readgz(OUT+'/producer.json.gz'))
        assert len(encode(result))<32*1024**2;path=OUT+f'/{ph}.json.gz';base.write(path,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={path:base.sha(path)},seconds=time.monotonic()-start,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as error:
        base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--preflight' in sys.argv)
