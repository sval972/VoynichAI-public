"""All-location-choice exact-root refit enclosure, with preserved originals."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
import copy,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1553_core as core,E1551 as prior,E1549_core as reference
from tools.E1519_cost import working_set
science=prior.science;base,archive,encode=prior.base,prior.archive,prior.encode
SOURCES=prior.SOURCES;OUT='results/E1553';REG='data/metadata/E1553_registration.json';PROTOCOL='experiments/E1553_MIXED_REFIT_ENCLOSURE_PROTOCOL.md';VIEWS=base.VIEWS

def labels_and_pairs(frames,meta,folds,audit):
    common,alignment=prior.match(frames,audit);assert alignment['summary']['shared_loci']==679 and alignment['summary']['groups']==43
    teachers={v:prior.source_labels(frames[v],meta['views'][v]['fits'],folds) for v in VIEWS};labels={r['group']:teachers[VIEWS[0]][r['group']] if teachers[VIEWS[0]][r['group']]==teachers[VIEWS[1]][r['group']] else None for r in common[VIEWS[0]]};return list(zip(*(common[v] for v in VIEWS),strict=True)),labels,alignment

def digest_ranges(d):return sha256(encode([[list(k),d['lower'][k],d['upper'][k]] for k in sorted(d['lower'].keys()|d['upper'].keys())])).hexdigest()

def score(paired,models,audit,budget,checkpoint):
    rows=[];bygroup=defaultdict(list)
    for aa,bb in paired:
        budget();assert aa['fold']==bb['fold'];fit=models[aa['fold']];alternatives=[]
        for v,r in zip(VIEWS,(aa,bb),strict=True):
            words=r['line'].split(' ')[1:];d=fit.tail(words,budget);alternatives.append(dict(witness=v,source_index=r['source_index'],tail_digest=sha256(encode(words)).hexdigest(),words=len(words),**d))
        row={k:aa[k] for k in ('page','locus','group','fold')};row['alternatives']=alternatives;rows.append(row);bygroup[aa['group']].append(row);checkpoint(dict(locus=aa['locus'],alternatives=[{k:d[k] for k in ('witness','opportunities','observed_repeat_events','upper','gap_bound_fraction')} for d in alternatives]))
    groups={}
    for g,rs in sorted(bygroup.items()):
        options=[[(F(d['gap_bound_fraction']),d['opportunities']) for d in r['alternatives']] for r in rs];floor,mask=core.minimum(options,audit);rate=1000*floor;groups[g]=dict(lines=len(rs),gap_bound_fraction=str(rate),gap_lower=science.float_lower(rate),minimizing_reading_indices=mask,minimizing_loci=[r['locus'] for r in rs],selected_opportunities=sum(options[i][j][1] for i,j in enumerate(mask)),selected_gap_bound_fraction=str(sum(options[i][j][0] for i,j in enumerate(mask))))
    bootstrap=science.exact_bootstrap(groups,1553000,audit);b=bootstrap['summary'];outcome=('ALL_LOCATION_CHOICE_EXACT_ROOT_REFIT_OBSTRUCTION' if F(b['low_bound_fraction'])>2 else 'COHORT_ONLY') if F(b['mean_bound_fraction'])>2 else 'UNRESOLVED_ENCLOSURE';return dict(outcome=outcome,rows=rows,groups=groups,bootstrap=bootstrap)

def evaluate(frames,meta,split,folds,audit,budget,checkpoint):
    for v in VIEWS:science.prepare(frames[v],meta['views'][v]['fits'],split,folds,audit)
    paired,labels,alignment=labels_and_pairs(frames,meta,folds,audit);assert alignment['summary']['common_words']=={'ZL_EVA':4968,'IT_EVA':5023};models={};certificates={}
    for f in range(5):
        training=[p for p in paired if p[0]['fold']!=f];support={z:dict(groups=len({a['group'] for a,b in training if labels[a['group']]==z}),folds=len({a['fold'] for a,b in training if labels[a['group']]==z}),minimum_words=sum(min(a['K']-1,b['K']-1) for a,b in training if labels[a['group']]==z)) for z in ('A','B')};assert all(d['groups']>=5 and d['folds']>=3 and d['minimum_words']>=100 for d in support.values()),'UNASSESSABLE_FIT_SUPPORT'
    for f in range(5):
        budget();m=core.Six(paired,labels,f,sorted(base.ALPHABET),audit,budget);models[f]=m;certificates[str(f)]=m.record|dict(common_count_ranges_digest=digest_ranges(m.common),class_count_ranges_digests={z:digest_ranges(c) for z,c in m.classes.items()});checkpoint(dict(stage='ALL_CHOICE_FIT_ENCLOSED',fold=f,record=certificates[str(f)]))
    return score(paired,models,audit,budget,checkpoint)|dict(alignment=alignment,common_labels=labels,fit_certificates=certificates,root_definition='Exact M_A(g)=prior, not all floating-program fits',coupling_relaxed_only_outward=True)

def encloses(p,x):assert F.from_float(float(p[0]))<=x<=F.from_float(float(p[1])),(p,str(x))

def qualify(record_dir):
    checks=0;alphabet=tuple('abnqy');paired=[];labels={}
    for i in range(4):
        a=['ay','qay','by'];b=['ay','qby','by'] if i%2==0 else ['an','qay','by','an'];identity=dict(group='g'+str(i),fold=i+1,locus='g'+str(i)+'.1');paired.append((identity|dict(line='a '+' '.join(a)),identity|dict(line='a '+' '.join(b))));labels['g'+str(i)]='A' if i%2==0 else 'B'
    for audit in (False,True):
        env=core.Six(paired,labels,0,alphabet,audit,lambda:None)
        for mask in product((0,1),repeat=4):
            selected=[p[j] for p,j in zip(paired,mask,strict=True)];common=Counter(w for r in selected for w in r['line'].split(' ')[1:]);classes={z:Counter(w for r in selected if labels[r['group']]==z for w in r['line'].split(' ')[1:]) for z in ('A','B')};features=core.features(list(common.elements()),audit)
            for k,n in features.items():assert env.common['lower'][k]<=n<=env.common['upper'][k]
            models={z:science.old.ProfileLaw(common,c,alphabet,audit) for z,c in classes.items()};q=science.old.MixtureLaw(list(models.values()),env.pi,False);norm=prior.lexical.Lexical(q,classes,False).certificate;truth=reference.Profiles(models,env.pi,classes,norm['unseen_gate'],audit,lambda:None);encloses(env.root,F.from_float(norm['unseen_gate']))
            for z in ('A','B'):
                for h in (0,1):encloses(env.models[z].q[h],models[z].initial['q'] if h else 1-models[z].initial['q']);checks+=1
            for w in ('ay','an','qay','qby','by','qqny'):
                for label in truth.den:
                    p=truth.mass(label,w);assert float(env.mass(label,w)[0])<=float(p[0]) and float(env.mass(label,w)[1])>=float(p[1]);checks+=1
    for n in range(1,5):
        for seed in range(8):
            options=[[(F((i+seed)%5-2,7),i%3+1),(F((i*3+seed)%7-3,11),i%4+1)] for i in range(n)];truth=min(sum(options[i][j][0] for i,j in enumerate(mask))/sum(options[i][j][1] for i,j in enumerate(mask)) for mask in product((0,1),repeat=n));a,ma=core.minimum(options,False);b,mb=core.minimum(options,True);assert a==b==truth and ma==mb;checks+=1
    dummy=core.Six.__new__(core.Six);dummy.audit=False;dummy.pi=F(1,3);dummy.vocab=['aa'];dummy.Qs={'aa':core.I.exact(F(1,2))};dummy.ratios={'aa':(F(1),F(1))};encloses(dummy.root_bounds(lambda:None),F(1,3));checks+=1
    frames,meta,split,folds=prior.fixture();results=[];receipts=[]
    for audit in (False,True):
        start=time.monotonic();peak=0
        def budget():
            nonlocal peak
            assert time.monotonic()-start<240,'OWNED_TIME_CAP';peak=max(peak,working_set());assert peak<512*1024**2,'OWNED_MEMORY_CAP'
        paired,labels,alignment=labels_and_pairs(frames,meta,folds,audit);assert len(paired)==679;training=[p for p in paired if p[0]['fold']!=0];changed=copy.deepcopy(paired)
        for aa,bb in changed:
            if aa['fold']==0:aa['line']='a qy qy';bb['line']='a qy qy qy'
        assert core.ranges([(a['line'].split(' ')[1:],b['line'].split(' ')[1:]) for a,b in training],audit)==core.ranges([(a['line'].split(' ')[1:],b['line'].split(' ')[1:]) for a,b in changed if a['fold']!=0],not audit)
        m=core.Six(paired,labels,0,sorted(base.ALPHABET),audit,budget)
        # Cost/control exercise only: one fit reused on invented words at all
        # loci; this is NOT an off-fold scientific result. Native uses five fits.
        result=score(paired,{f:m for f in range(5)},audit,budget,lambda r:None);result['certificate']=m.record;size=len(encode(result));assert size<32*1024**2;budget();results.append(result);receipts.append(dict(auditor=audit,seconds=time.monotonic()-start,peak_working_set_bytes=peak,result_bytes=size,fullsize_geometry_only_one_fit_not_native_crossfit=True));phase='auditor' if audit else 'producer';base.write(record_dir+'/'+phase+'.json.gz',result,True);base.write(record_dir+'/'+phase+'_complete.json',receipts[-1])
    maximum=science.compare(*results);science.compare(results[0],json.loads(encode(results[0])));return dict(status='PASS',source_payload_reads=0,exact_enclosure_checks=checks,all16coherent_fitting_choices=True,fractional_minima_exhaustive=True,queryfold_count_exclusion=True,fullsize_receipts=receipts,maximum_audit_delta=maximum)

def main(audit,owned):
    if owned:
        record_dir=OUT+'/owned_schema_v1' if '--owned-schema' in sys.argv else OUT
        assert not (ROOT/record_dir/'owned_started.json').exists(),'Owned namespace CLOSED'
        base.write(record_dir+'/owned_started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1553.py'),core_sha256=base.sha('tools/E1553_core.py')))
        try:r=qualify(record_dir);base.write(record_dir+'/owned_qualification.json',r);print(json.dumps(r));return
        except BaseException as e:base.write(record_dir+'/owned_original_failure.json',dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0,no_rerun=True));raise
    reg=base.load(REG);assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items());freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1553.py','tools/E1553_core.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    ph='auditor' if audit else 'producer';start=time.monotonic();peak=0;consumed=[];base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=SOURCES[ph]))
    def budget():
        nonlocal peak
        assert time.monotonic()-start<300,'TIME_CAP';peak=max(peak,working_set());assert peak<768*1024**2,'MEMORY_CAP'
    try:
        data=[]
        with (ROOT/OUT/f'{ph}_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            for path,h in SOURCES[ph].items():
                budget();consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=h))+'\n');journal.flush();d=json.loads(archive.read_once(path,h,cap=64*1024**2));data.append(dict(views={v:dict(fits=d['views'][v]['fits']) for v in VIEWS}) if path.endswith(f'{ph}.json.gz') else d)
            def checkpoint(d):progress.write(encode(d).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(dict(zip(VIEWS,data[:2],strict=True)),data[2],base.load('data/metadata/folio_split.json'),base.load('data/metadata/E005_development_folds.json')['folds'],audit,budget,checkpoint)
        budget();assert len(encode(result))<32*1024**2;result=json.loads(encode(result));maximum=None
        if audit:
            p=OUT+'/producer.json.gz';receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={p:base.sha(p)};maximum=science.compare(result,base.readgz(p))
        p=OUT+f'/{ph}.json.gz';base.write(p,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={p:base.sha(p)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise

if __name__=='__main__':main('--audit' in sys.argv,'--owned' in sys.argv or '--owned-schema' in sys.argv)
