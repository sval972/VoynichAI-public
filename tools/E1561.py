"""Same conditional body laws, existing common fits, four coherent worlds."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from math import inf,nextafter
from pathlib import Path
import copy,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1555 as common,E1559_core as core
from tools.E1519_cost import working_set
science,base,archive,encode,I=common.science,common.base,common.archive,common.encode,core.I
SOURCES=common.SOURCES;CANONICAL=common.CANONICAL
OUT='results/E1561';REG='data/metadata/E1561_registration.json';PROTOCOL='experiments/E1561_COMMON_SCAFFOLD_BODY_PROTOCOL.md'


def decision(cells):
    means=all(F(d['bootstrap']['summary']['mean_bound_fraction'])>2 for d in cells.values());robust=all(F(d['bootstrap']['summary']['low_bound_fraction'])>2 for d in cells.values());return ('COMMON_FOUR_WORLD_GROUP_ROBUST_BODY_OBSTRUCTION' if robust else 'COMMON_FOUR_WORLD_COHORT_BODY_OBSTRUCTION') if means else 'COMMON_BODY_OBSTRUCTION_UNRESOLVED'


def score(frame,scaffolds,audit,budget,checkpoint):
    rows=[];groups={}
    for raw in frame:
        budget();words=raw['line'].split(' ')[1:];d=core.tail(words,scaffolds[raw['fold']],audit,budget);identity={k:raw[k] for k in ('source_index','page','locus','group','fold')};row=identity|dict(words=len(words),tail_digest=sha256(encode(words)).hexdigest())|d;rows.append(row);g=groups.setdefault(raw['group'],dict(lines=0,opportunities=0,observed_repeat_events=0,upper_expected=0.,fully_given_targets=0));g['lines']+=1;g['opportunities']+=d['opportunities'];g['observed_repeat_events']+=d['observed_repeat_events'];g['fully_given_targets']+=d['fully_given_targets']
        if d['upper_expected']:g['upper_expected']=nextafter(g['upper_expected']+d['upper_expected'],inf)
        checkpoint({k:row[k] for k in ('source_index','locus','group','opportunities','observed_repeat_events','upper_expected','fully_given_targets')})
    for g in groups.values():
        gap=1000*(F(g['observed_repeat_events'])-F.from_float(g['upper_expected']))/g['opportunities'];g.update(gap_bound_fraction=str(gap),gap_lower=science.float_lower(gap),observed_rate=float(F(1000*g['observed_repeat_events'],g['opportunities'])),upper_expected_rate=float(I.divide(I.positive_mul(I.point(1000),I.point(g['upper_expected'])),I.point(g['opportunities']))[1]) if g['upper_expected'] else 0.)
    return dict(rows=rows,groups=groups,bootstrap=science.exact_bootstrap(groups,1561000,audit),support=dict(lines=len(rows),groups=len(groups),tailwords=sum(r['words'] for r in rows),opportunities=sum(r['opportunities'] for r in rows),repeat_events=sum(r['observed_repeat_events'] for r in rows),fully_given_targets=sum(r['fully_given_targets'] for r in rows)))


def identity(cell):
    keys=('source_index','page','locus','group','fold','words','tail_digest','opportunities','observed_repeat_events','fully_given_targets');targetkeys=('position','scaffold_given','compatible_earlier_unique','event')
    return [dict(row={k:r[k] for k in keys},targets=[{k:t[k] for k in targetkeys} for t in r['targets']]) for r in cell['rows']]


def evaluate(frames,canonical,split,folds,audit,budget,checkpoint):
    rows,alignment,labels,snapshots=common.prepare(frames,canonical,split,folds,audit,False);limit=max(len(w) for rs in rows.values() for r in rs for w in r['line'].split(' ')[1:]);cells={};certs={}
    for fitted in base.VIEWS:
        scaffolds={};certs[fitted]={}
        for f,d in snapshots[fitted].items():
            budget();stored=canonical['new_fit_records'][fitted][str(f)];cert=stored['new_lexical_normalization'];models={z:science.old.ProfileLaw(d['counts'],d['classes'][z],sorted(base.ALPHABET),audit) for z in ('A','B')};profiles=core.six.Profiles(models,d['prior'],d['classes'],cert['unseen_gate'],audit,budget);science.compare(profiles.certificate,stored['six_profile_certificate']);scaffolds[f]=core.Scaffold(profiles,limit,audit,budget);certs[fitted][str(f)]=dict(snapshot=d['record'],frozen_gate_hex=cert['unseen_gate'].hex(),six_profile_certificate=profiles.certificate,scaffold_certificate={k:v for k,v in scaffolds[f].certificate.items() if k!='method'});checkpoint(dict(stage='COMMON_SCAFFOLD_READY',fit=fitted,fold=f,limit=limit))
        for observed in base.VIEWS:
            name=fitted+'__'+observed;d=score(rows[observed],scaffolds,audit,budget,lambda r:checkpoint(r|dict(cell=name)));s=d['support'];assert (s['lines'],s['groups'],s['tailwords'],s['opportunities'],s['repeat_events'])=={'ZL_EVA':(679,43,4968,4289,174),'IT_EVA':(679,43,5023,4344,181)}[observed];cells[name]=d
        for f,s in scaffolds.items():certs[fitted][str(f)]['conditional_normalizers']=[s.details[k] for k in sorted(s.details)]
    first=next(iter(cells.values()))['bootstrap'];assert all(d['bootstrap']['groups']==first['groups'] and d['bootstrap']['indices']==first['indices'] for d in cells.values())
    for observed in base.VIEWS:assert identity(cells[base.VIEWS[0]+'__'+observed])==identity(cells[base.VIEWS[1]+'__'+observed])
    return dict(outcome=decision(cells),cells=cells,alignment=alignment,class_provenance=labels,common_fit_certificates=certs,no_new_fit_or_root=True,not_all_mixed_reading_refit_robustness=True,unmatched_rows_not_fit_query_or_context=True,not_rescue_of_closed_VAL_transport=True)


def qualify():
    from tools.E1559_order2_check import Model
    start=time.monotonic();rows=[dict(source_index=i,locus=f'owned{i}r.1',page=f'owned{i}r',group=f'owned{i}',fold=i%2,line='o '+' '.join(words)) for i,words in enumerate((('aaa','aya','aaa'),('qa','qn','qa'),('aa','aaa','aya')))]
    # The invented model alphabet excludes n; use admitted y instead.
    rows[1]['line']='o qa qy qa';classes=dict(A=Counter({'aa':3,'qay':2}),B=Counter({'ay':2,'qq':4}));outputs=[]
    for audit in (False,True):
        configs=[]
        for offset in (0,2):
            models={z:Model(offset+i) for i,z in enumerate(('A','B'))};p=core.six.Profiles(models,F(2,5),classes,.375,audit,lambda:None);s=core.Scaffold(p,3,audit,lambda:None);configs.append({0:s,1:s})
        cells={f'{m}__{o}':score(rows,configs[m],audit,lambda:None,lambda r:None) for m in (0,1) for o in (0,1)}
        first=next(iter(cells.values()))['bootstrap'];assert all(c['bootstrap']['indices']==first['indices'] for c in cells.values());assert all(c['support']['opportunities']==6 and c['support']['repeat_events']==2 for c in cells.values());assert identity(cells['0__0'])==identity(cells['1__0']);assert abs(cells['0__0']['groups']['owned0']['upper_expected']-cells['1__0']['groups']['owned0']['upper_expected'])>1e-6
        outputs.append(json.loads(encode(cells)))
    maximum=science.compare(*outputs);science.compare(outputs[0],json.loads(encode(outputs[0])))
    # Actual first word matches a later target, but must never be a donor.
    ff=[dict(rows[0],line='aaa aya aaa')];d=score(ff,configs[0],False,lambda:None,lambda r:None);assert d['support']['repeat_events']==0 and d['support']['opportunities']==1
    for means,lows,want in (([3]*4,[2.5]*4,'COMMON_FOUR_WORLD_GROUP_ROBUST_BODY_OBSTRUCTION'),([3]*4,[1,2.5,2.5,2.5],'COMMON_FOUR_WORLD_COHORT_BODY_OBSTRUCTION'),([1,3,3,3],[0,2.5,2.5,2.5],'COMMON_BODY_OBSTRUCTION_UNRESOLVED')):
        cells={str(i):dict(bootstrap=dict(summary=dict(mean_bound_fraction=str(m),low_bound_fraction=str(l)))) for i,(m,l) in enumerate(zip(means,lows,strict=True))};assert decision(cells)==want
    return dict(status='PASS',source_payload_reads=0,seconds=time.monotonic()-start,maximum_audit_delta=maximum,all_four_paired_indices=True,identical_events_flags_across_fits=True,distinct_probabilities_across_fits=True,actual_first_never_donor=True,all_targets_and_JSON=True,existing_common_prepare_and_math_qualifications_reused=True,no_new_root_or_cost_campaign=True)


def main():
    if '--owned' in sys.argv:
        path=OUT+'/qualification/'+str(time.time_ns());base.write(path+'/started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1561.py')))
        try:r=qualify();base.write(path+'/complete.json',r);print(json.dumps(r|dict(receipt=path+'/complete.json')));return
        except BaseException as e:base.write(path+'/original_failure.json',dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0));raise
    audit='--audit' in sys.argv;ph='auditor' if audit else 'producer';reg=base.load(REG);assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items());assert base.load(reg['qualification'])['status']=='PASS';freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1561.py','tools/E1559_core.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    start=time.monotonic();peak=0;consumed=[];base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=SOURCES))
    def budget():
        nonlocal peak
        assert time.monotonic()-start<300,'TIME_CAP';peak=max(peak,working_set());assert peak<768*1024**2,'MEMORY_CAP'
    try:
        data={}
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            for path,h in SOURCES.items():budget();consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=h))+'\n');journal.flush();data[path]=json.loads(archive.read_once(path,h,cap=64*1024**2))
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate({v:data[f'results/E1165/v1/{v}/frame.json.gz'] for v in base.VIEWS},data[CANONICAL],base.load('data/metadata/folio_split.json'),base.load('data/metadata/E005_development_folds.json')['folds'],audit,budget,checkpoint)
        budget();result=json.loads(encode(result));assert len(encode(result))<=32*1024**2;maximum=None
        if audit:
            p=OUT+'/producer.json.gz';r=base.load(OUT+'/producer_complete.json');assert r['freeze_commit']==freeze and r['outputs']=={p:base.sha(p)};maximum=science.compare(result,base.readgz(p))
        p=OUT+f'/{ph}.json.gz';base.write(p,result,True);r=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={p:base.sha(p)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',r);print(json.dumps(r))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main()
