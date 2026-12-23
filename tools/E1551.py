"""Refit fixed six-profile envelopes on common loci; cross both literal readings."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import groupby
from math import inf,nextafter
from pathlib import Path
import copy,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1539 as science,E1549_core as core,E1491 as lexical
from tools.E1519_cost import working_set
base,archive,encode,I=science.base,science.archive,science.encode,science.I
SOURCES=science.SOURCES;VIEWS=base.VIEWS
OUT='results/E1551';REG='data/metadata/E1551_registration.json';PROTOCOL='experiments/E1551_COMMON_LOCATION_REFIT_PROTOCOL.md'


def key(r):return r['page'],r['locus']


def match(frames,audit):
    # E1326's dictionary/ordered-merge algorithms, adapted locally to avoid
    # importing its historical LINE-model worker and private-input machinery.
    left,right=[frames[v] for v in VIEWS]
    if audit:
        merged={}
        ordered=sorted([(key(r),i,r) for i,rows in enumerate((left,right)) for r in rows],key=lambda item:(item[0],item[1]))
        for k,items in groupby(ordered,key=lambda x:x[0]):
            block={}
            for _,i,r in items:assert i not in block;block[i]=r
            merged[k]=(block.get(0),block.get(1))
    else:
        tables=[{key(r):r for r in rows} for rows in (left,right)];assert all(len(t)==len(rows) for t,rows in zip(tables,(left,right),strict=True));merged={k:tuple(t.get(k) for t in tables) for k in sorted(tables[0].keys()|tables[1].keys())}
    paired=[];agreement=dict(tail=0,count=0,lengths=0)
    for k,(a,b) in merged.items():
        if a is None or b is None:continue
        assert (a['group'],a['fold'])==(b['group'],b['fold']);aa,bb=[r['line'].split(' ')[1:] for r in (a,b)];agreement['tail']+=aa==bb;agreement['count']+=len(aa)==len(bb);agreement['lengths']+=list(map(len,aa))==list(map(len,bb));paired.append((a,b))
    shared={key(a) for a,b in paired};ledger={}
    for v,rows in frames.items():
        ledger[v]=[{k:r[k] for k in ('source_index','page','locus','group','fold')}|dict(status='COMMON_LOCATION' if key(r) in shared else 'UNMATCHED_RETAINED',tail_words=r['K']-1,tail_digest=sha256(encode(r['line'].split(' ')[1:])).hexdigest()) for r in sorted(rows,key=lambda r:r['source_index'])]
    common={v:[pair[i] for pair in paired] for i,v in enumerate(VIEWS)};summary=dict(shared_loci=len(paired),groups=len({a['group'] for a,b in paired}),agreement=agreement,unmatched={v:sum(r['status']=='UNMATCHED_RETAINED' for r in rows) for v,rows in ledger.items()},common_words={v:sum(r['K']-1 for r in rows) for v,rows in common.items()})
    return common,dict(original_row_ledger=ledger,summary=summary)


def source_labels(frame,fits,folds):
    labels={r['group']:None for r in frame}
    for f,fit in fits.items():
        for z,groups in fit['fitting_groups'].items():
            assert z in ('A','B')
            for g in groups:assert g in labels and folds[g]!=int(f) and labels[g] in (None,z);labels[g]=z
    for g,z in labels.items():
        if z is not None:
            for f,fit in fits.items():
                if int(f)!=folds[g]:assert g in fit['fitting_groups'][z]
    return labels


def snapshot(rows,labels,fold,audit):
    training=[r for r in rows if r['fold']!=fold];groups={z:sorted({r['group'] for r in training if labels[r['group']]==z}) for z in ('A','B')};classes={z:Counter() for z in groups};counts=Counter()
    if audit:
        for r in reversed(training):
            for w in reversed(r['line'].split(' ')[1:]):
                counts[w]+=1
                if labels[r['group']] in classes:classes[labels[r['group']]][w]+=1
    else:
        counts=Counter(w for r in training for w in r['line'].split(' ')[1:]);classes={z:Counter(w for r in training if labels[r['group']]==z for w in r['line'].split(' ')[1:]) for z in groups}
    support={z:dict(groups=len(gs),folds=len({r['fold'] for r in training if r['group'] in gs}),words=classes[z].total()) for z,gs in groups.items()};p=F(len(groups['A'])+1,sum(map(len,groups.values()))+2);locs=sorted([r[k] for k in ('page','locus','group','fold')] for r in training);record=dict(excluded_fold=fold,fitting_groups=groups,prior_exact=str(p),count_digest=sha256(encode(counts)).hexdigest(),class_digests={z:sha256(encode(c)).hexdigest() for z,c in classes.items()},fitting_loci_digest=sha256(encode(locs)).hexdigest(),source_indices=[r['source_index'] for r in training],support=support,passes=all(s['groups']>=5 and s['folds']>=3 and s['words']>=100 for s in support.values()),lines=len(training),words=counts.total())
    return dict(counts=counts,classes=classes,prior=p,record=record)


def fit_worlds(common,labels,audit,budget,checkpoint):
    snapshots={v:{f:snapshot(rows,labels,f,audit) for f in range(5)} for v,rows in common.items()}
    for f in range(5):
        a,b=[snapshots[v][f]['record'] for v in VIEWS];assert all(a[k]==b[k] for k in ('fitting_groups','prior_exact','fitting_loci_digest'))
    records={v:{str(f):d['record'] for f,d in fits.items()} for v,fits in snapshots.items()}
    if not all(r['passes'] for fits in records.values() for r in fits.values()):return None,records
    built={}
    for v,fits in snapshots.items():
        built[v]={}
        for f,d in fits.items():
            budget();models={z:science.old.ProfileLaw(d['counts'],d['classes'][z],sorted(base.ALPHABET),audit) for z in ('A','B')};q=science.old.MixtureLaw(list(models.values()),d['prior'],False)
            # New fit on new TRAIN counts, same deterministic normalization
            # estimator for both phases. Never invoke the old file-based run.
            norm=lexical.Lexical(q,d['classes'],False).certificate;profiles=core.Profiles(models,d['prior'],d['classes'],norm['unseen_gate'],audit,budget);built[v][f]=profiles;records[v][str(f)]=d['record']|dict(new_lexical_normalization=norm,six_profile_certificate=profiles.certificate);checkpoint(dict(stage='COMMON_MODEL_FIT_COMPLETE',model_witness=v,fold=f,record=records[v][str(f)]))
    return built,records


def score(rows,profiles,audit,budget,checkpoint):
    groups={};output=[]
    for raw in rows:
        budget();ws=raw['line'].split(' ')[1:];result=core.tail(ws,profiles[raw['fold']],audit,budget);r={k:raw[k] for k in ('source_index','page','locus','group','fold')};r.update(words=len(ws),tail_digest=sha256(encode(ws)).hexdigest());g=groups.setdefault(r['group'],dict(lines=0,opportunities=0,observed_repeat_events=0,upper_expected={name:0. for name in ('four','count50','six')}));g['lines']+=1;g['opportunities']+=result['opportunities'];g['observed_repeat_events']+=result['observed_repeat_events']
        for name,up in result['upper_expected'].items():
            if up:g['upper_expected'][name]=nextafter(g['upper_expected'][name]+up,inf)
        output.append(r|result);checkpoint(dict(source_index=r['source_index'],group=r['group'],opportunities=result['opportunities'],observed_repeat_events=result['observed_repeat_events'],upper_expected=result['upper_expected']))
    for g in groups.values():
        g['observed_rate']=float(F(1000*g['observed_repeat_events'],g['opportunities']));g['upper_expected_rates']={}
        for name,up in g['upper_expected'].items():
            gap=1000*(F(g['observed_repeat_events'])-F.from_float(up))/g['opportunities'];g[name+'_gap_bound_fraction']=str(gap);g[name+'_gap_lower']=science.float_lower(gap);g['upper_expected_rates'][name]=float(I.divide(I.positive_mul(I.point(1000),I.point(up)),I.point(g['opportunities']))[1]) if up else 0.
        g['gap_lower']=g['six_gap_lower'];g['gap_bound_fraction']=g['six_gap_bound_fraction'];assert g['upper_expected']['six']>=max(g['upper_expected']['four'],g['upper_expected']['count50'])
    return dict(rows=output,groups=groups,bootstrap=science.exact_bootstrap(groups,1551000,audit),support=dict(lines=len(rows),tailwords=sum(r['words'] for r in output),groups=len(groups),opportunities=sum(r['opportunities'] for r in output)))


def decision(cells):
    means=all(F(d['bootstrap']['summary']['mean_bound_fraction'])>2 for d in cells.values());robust=all(F(d['bootstrap']['summary']['low_bound_fraction'])>2 for d in cells.values());return ('MATCHED_REFIT_FOUR_CELL_ROBUST_OBSTRUCTION' if robust else 'MATCHED_REFIT_FOUR_CELL_COHORT_OBSTRUCTION') if means else 'MATCHED_REFIT_OBSTRUCTION_UNRESOLVED'


def evaluate(frames,metadata,split,folds,audit,budget,checkpoint,owned=False):
    teachers={};original_shapes=[];original_barriers={}
    for v in VIEWS:
        budget();fits=metadata['views'][v]['fits'];original,prepared=science.prepare(frames[v],fits,split,folds,audit);teachers[v]=source_labels(frames[v],fits,folds);original_shapes.append((len(original),sum(r['words'] for r in original),len({r['group'] for r in original})));original_barriers[v]={str(f):{k:d['fit'][k] for k in ('prior_exact','fitting_groups','count_digest','class_digests')} for f,d in prepared.items()}
    if not owned:assert original_shapes==[(682,5000,43),(1575,12676,45)]
    common,alignment=match(frames,audit);s=alignment['summary'];assert s['shared_loci']==679 and s['groups']==43 and s['unmatched']=={'ZL_EVA':3,'IT_EVA':896}
    if not owned:assert s['common_words']=={'ZL_EVA':4968,'IT_EVA':5023}
    gs=sorted({r['group'] for r in common[VIEWS[0]]});labels={g:teachers[VIEWS[0]][g] if teachers[VIEWS[0]][g]==teachers[VIEWS[1]][g] and teachers[VIEWS[0]][g] in ('A','B') else None for g in gs};label_record={g:dict(source_labels={v:teachers[v][g] for v in VIEWS},common_label=labels[g]) for g in gs};checkpoint(dict(stage='COMMON_FRAME_READY',alignment=alignment,labels=label_record));built,records=fit_worlds(common,labels,audit,budget,checkpoint)
    info=dict(alignment=alignment,class_provenance=label_record,original_fit_barriers=original_barriers,new_fit_records=records)
    if built is None:return dict(outcome='UNASSESSABLE_FIT_SUPPORT',**info)
    cells={}
    for model in VIEWS:
        for observed in VIEWS:
            name=model+'__'+observed;d=score(common[observed],built[model],audit,budget,lambda r:checkpoint(r|dict(cell=name)));assert d['support']['lines']==679 and d['support']['groups']==43
            if not owned:assert (d['support']['tailwords'],d['support']['opportunities'])=={'ZL_EVA':(4968,4289),'IT_EVA':(5023,4344)}[observed]
            cells[name]=d
    first=next(iter(cells.values()))['bootstrap']
    assert all(d['bootstrap']['groups']==first['groups'] and d['bootstrap']['indices']==first['indices'] for d in cells.values())
    for obs in VIEWS:
        a,b=[cells[m+'__'+obs] for m in VIEWS]
        assert [{k:r[k] for k in ('source_index','locus','group','tail_digest','words','opportunities','observed_repeat_events')} for r in a['rows']]==[{k:r[k] for k in ('source_index','locus','group','tail_digest','words','opportunities','observed_repeat_events')} for r in b['rows']]
    return dict(outcome=decision(cells),cells=cells,**info,empirical_weight_exact='1/2',paired_all_four_cells=True,not_an_all_mixed_transcription_refit_floor=True)


def word(i):
    letters=base.ALPHABET;code=[];x=i%1024
    for _ in range(3):code.append(letters[x%len(letters)]);x//=len(letters)
    return ('q' if i%3==0 else 'a')+''.join(code)+('y' if i%2 else 'n')


def fixture():
    split={f'ownedg{g}':dict(split='train',pages=[f'ownedg{g}r']) for g in range(45)};folds={g:i%5 for i,g in enumerate(split)};frames={};meta=dict(views={})
    for vi,v in enumerate(VIEWS):
        rows=[]
        for i in range(679):
            g=f'ownedg{i%43}';ws=[word(i*17+j*7) for j in range(2+i%12)]
            if vi and i%7==0:ws.append(word(i+500))
            if vi and i%11==0:ws=[w[:2]+'o'+w[3:] for w in ws]
            full=['o',*ws];rows.append(dict(source_index=10000*vi+i,page=g+'r',locus=g+'r.common'+str(i),group=g,fold=folds[g],K=len(full),glyphs=sum(map(len,full)),line=' '.join(full)))
        for i in range(3 if vi==0 else 896):
            g=f'ownedg{i%(43 if vi==0 else 45)}';full=['o',*(word(i*19+j) for j in range(2+i%12))];rows.append(dict(source_index=10000*vi+679+i,page=g+'r',locus=g+'r.only'+str(vi)+'x'+str(i),group=g,fold=folds[g],K=len(full),glyphs=sum(map(len,full)),line=' '.join(full)))
        frames[v]=rows;labels={g:('A' if int(g[6:])%2==0 else 'B') for g in {r['group'] for r in rows}}
        if vi:labels['ownedg42']='B'
        fits={}
        for f in range(5):
            d=snapshot(rows,labels,f,False);r=d['record'];fits[str(f)]={k:r[k] for k in ('prior_exact','fitting_groups','count_digest','class_digests')}
        meta['views'][v]=dict(fits=fits)
    return frames,meta,split,folds


def qualify():
    frames,meta,split,folds=fixture();common,a=match(frames,False);common2,b=match(frames,True);assert a==b and common==common2
    duplicate=copy.deepcopy(frames);duplicate[VIEWS[0]].append(copy.deepcopy(duplicate[VIEWS[0]][0]))
    for audit in (False,True):
        try:match(duplicate,audit)
        except AssertionError:pass
        else:raise AssertionError('duplicate locus')
    teachers={v:source_labels(frames[v],meta['views'][v]['fits'],folds) for v in VIEWS};labels={g:teachers[VIEWS[0]][g] if teachers[VIEWS[0]][g]==teachers[VIEWS[1]][g] else None for g in teachers[VIEWS[0]]};assert labels['ownedg42'] is None
    before=snapshot(common[VIEWS[0]],labels,0,False);changed=copy.deepcopy(common[VIEWS[0]])
    for r in changed:
        if r['fold']==0:r['line']='o qaaaaay qaaaaay'
    after=snapshot(changed,labels,0,True);assert before==after
    wrong=copy.deepcopy(meta['views'][VIEWS[0]]['fits']);known=next(iter(wrong['0']['fitting_groups']['A']));wrong['1' if folds[known]!=1 else '2']['fitting_groups']['B'].append(known)
    try:source_labels(frames[VIEWS[0]],wrong,folds)
    except AssertionError:pass
    else:raise AssertionError('conflicting teacher')
    try:science.prepare([dict(frames[VIEWS[0]][0],analysis_role='val')],meta['views'][VIEWS[0]]['fits'],split,folds,False)
    except AssertionError:pass
    else:raise AssertionError('protected role')
    for means,lows,expected in (([3]*4,[2.5]*4,'MATCHED_REFIT_FOUR_CELL_ROBUST_OBSTRUCTION'),([3]*4,[1,2.5,2.5,2.5],'MATCHED_REFIT_FOUR_CELL_COHORT_OBSTRUCTION'),([1,3,3,3],[0,2.5,2.5,2.5],'MATCHED_REFIT_OBSTRUCTION_UNRESOLVED')):
        cells={str(i):dict(bootstrap=dict(summary=dict(mean_bound_fraction=str(m),low_bound_fraction=str(l)))) for i,(m,l) in enumerate(zip(means,lows,strict=True))};assert decision(cells)==expected
    outputs=[];receipts=[]
    for audit in (False,True):
        start=time.monotonic();peak=0
        def budget():
            nonlocal peak
            assert time.monotonic()-start<90,'OWNED_TIME_CAP';peak=max(peak,working_set());assert peak<512*1024**2,'OWNED_MEMORY_CAP'
        result=evaluate(frames,meta,split,folds,audit,budget,lambda r:None,owned=True);size=len(encode(result));assert size<=32*1024**2;budget();assert result['paired_all_four_cells'];outputs.append(result);receipts.append(dict(auditor=audit,seconds=time.monotonic()-start,result_bytes=size,peak_working_set_bytes=peak))
    maximum=science.compare(*outputs);science.compare(outputs[0],json.loads(encode(outputs[0])))
    return dict(status='PASS',source_payload_reads=0,fullsize_receipts=receipts,maximum_audit_delta=maximum,dictionary_and_merge_matching=True,all_unmatched_rows_retained=True,source_conflict_and_role_refused=True,queryfold_spelling_does_not_enter_fit=True,discordant_group_unknown_not_dropped=True,identical_priors_and_physical_fit_masks=True,all_four_decision_and_paired_bootstrap=True,new_normalization_estimator_shared_not_old_worker=True)


def main(audit,owned):
    if owned:
        base.write(OUT+'/owned_started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1551.py')))
        try:r=qualify();base.write(OUT+'/owned_qualification.json',r);print(json.dumps(r));return
        except BaseException as e:base.write(OUT+'/owned_original_failure.json',dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0,no_rerun=True));raise
    reg=base.load(REG);assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items());ph='auditor' if audit else 'producer';freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1551.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    start=time.monotonic();peak=0;consumed=[];base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=SOURCES[ph]))
    def budget():
        nonlocal peak
        assert time.monotonic()-start<300,'TIME_CAP';peak=max(peak,working_set());assert peak<768*1024**2,'MEMORY_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            data=[]
            for path,h in SOURCES[ph].items():
                budget();consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=h))+'\n');journal.flush();obj=json.loads(archive.read_once(path,h,cap=64*1024**2))
                if path.endswith(f'{ph}.json.gz'):obj=dict(views={v:dict(fits=obj['views'][v]['fits']) for v in VIEWS})
                data.append(obj)
            def checkpoint(r):progress.write(encode(r).decode());progress.flush();assert progress.tell()<16*1024**2
            result=evaluate(dict(zip(VIEWS,data[:2],strict=True)),data[2],base.load('data/metadata/folio_split.json'),base.load('data/metadata/E005_development_folds.json')['folds'],audit,budget,checkpoint)
        budget();result=json.loads(encode(result));assert len(encode(result))<=32*1024**2;maximum=None
        if audit:
            p=OUT+'/producer.json.gz';r=base.load(OUT+'/producer_complete.json');assert r['freeze_commit']==freeze and r['outputs']=={p:base.sha(p)};maximum=science.compare(result,base.readgz(p))
        p=OUT+f'/{ph}.json.gz';base.write(p,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={p:base.sha(p)},seconds=time.monotonic()-start,peak_working_set_bytes=peak,maximum_audit_delta=maximum);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--owned' in sys.argv)
