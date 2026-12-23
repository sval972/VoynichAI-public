"""Conservative whole-line witness-choice envelope; no synthetic transcription."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
import json,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1504 as old
from tools import E1491 as prior
from tools import E1515_math as core
base,archive,encode=old.base,old.archive,old.encode
OUT='results/E1515';REG='data/metadata/E1515_registration.json';PROTOCOL='experiments/E1515_WITNESS_CHOICE_BODY_FLOOR_PROTOCOL.md'
SOURCE={'producer':'a53e78e0ac2555ac21fd8c67f484cafe2f6b63617d7c756acfc2976e6a7d0de4','auditor':'35669f09db17fb6e8ba3af6de14d651e60c826009bd94c71920c08741942a53e'}
FRAME={'ZL_EVA':'5fa1f5af7e1fbd2780a3257f7e070f35063bf9006af088bbf8bc8cdb2b4fc22c','IT_EVA':'420a1d9b40f2d567a3162ed66ba65b7e21359dbf8f193939e144707b6722b72b'}
def source(ph):return f'results/E1504/{ph}.json.gz'


def project(view,v,split,folds,audit,budget):
    rows=view['rows'];expected=view['expected_rows'];features=view['features'];flags=[f['flags'] for f in features];assert len(rows)==len(expected) and all(type(f['length']) is int and f['length']>0 and type(f['flags']) is int and 0<=f['flags']<4 for f in features);seen=set();out={}
    for row,values in zip(rows,expected,strict=True):
        budget();assert row['source_index'] not in seen and row['locus'] not in out;seen.add(row['source_index']);assert split[row['group']]['split']=='train' and row['page'] in split[row['group']]['pages'] and row['fold']==folds[row['group']]
        assert 2<=len(row['states'])<=63 and all(type(i) is int and 0<=i<len(features) for i in row['states']) and row['lengths']==[features[i]['length'] for i in row['states']]
        exact=[F(x) for x in values];recomputed=old.core.expected(row,flags,audit);assert list(recomputed)==exact;actual=old.core.parts(row['states'],flags,audit);delta=F(actual[2])-exact[2];assert delta==F(actual[0])-exact[0] and F(actual[1])==exact[1]
        record={k:row[k] for k in ('source_index','locus','page','group','fold','tail_digest')};record.update(witness=v,original_frame_sha256=FRAME[v],tail_words=len(row['states']),junctions=len(row['states'])-1,observed_adjacent=actual[0],observed_chord=actual[1],observed_closed=actual[2],expected_exact=list(map(str,exact)),delta_exact=str(delta));out[row['locus']]=record
    return out


def align(indexes):
    left,right=base.VIEWS;common=sorted(set(indexes[left])&set(indexes[right]));paired=[];unmatched={v:[] for v in base.VIEWS}
    for locus in common:
        options=[indexes[v][locus] for v in base.VIEWS];assert all(options[0][k]==options[1][k] for k in ('locus','page','group','fold'))
        paired.append(dict(locus=locus,page=options[0]['page'],group=options[0]['group'],fold=options[0]['fold'],options=options))
    for v in base.VIEWS:
        unmatched[v]=[{k:r[k] for k in ('source_index','locus','page','group','fold','tail_digest','tail_words')}|dict(reason='MISSING_OTHER_ELIGIBLE_LOCUS') for locus,r in sorted(indexes[v].items()) if locus not in set(common)]
    groups={r['group'] for r in paired};support=dict(paired_loci=len(paired),groups=len(groups),original_lines={v:len(xs) for v,xs in indexes.items()},matched_tail_words={v:sum(r['options'][i]['tail_words'] for r in paired) for i,v in enumerate(base.VIEWS)},unmatched_lines={v:len(xs) for v,xs in unmatched.items()},passes=len(paired)>=300 and len(groups)>=30)
    return dict(paired=paired,unmatched=unmatched,support=support)


def analyze(data,audit,budget,checkpoint):
    bygroup=defaultdict(list)
    for row in data['paired']:bygroup[row['group']].append(row)
    groups={};work=[];minimum=[];maximum=[];pure={v:[] for v in base.VIEWS}
    for g,rs in sorted(bygroup.items()):
        budget();options=[[(F(x['delta_exact']),x['junctions']) for x in r['options']] for r in rs];lo,lw=core.optimize(options,False,audit);hi,hw=core.optimize(options,True,audit);work.append(dict(group=g,minimum=lw,maximum=hw));low,high=F(lo['ratio_exact']),F(hi['ratio_exact']);assert low<=high
        minimum.append(dict(group=g,glyphs=1,gain_bits=float(1000*low)));maximum.append(dict(group=g,glyphs=1,gain_bits=float(1000*high)));points={}
        for i,v in enumerate(base.VIEWS):
            D=sum((p[i][0] for p in options),F());J=sum(p[i][1] for p in options);r=D/J;assert low<=r<=high;pure[v].append(r);points[v]=dict(numerator_exact=str(D),junctions=J,ratio_exact=str(r))
        groups[g]=dict(loci=[r['locus'] for r in rs],minimum=lo,maximum=hi,pure_matched_views=points);checkpoint(dict(group=g,status='EXACT_BOUNDS_CERTIFIED',minimum=lo,maximum=hi))
    floor=sum((F(g['minimum']['ratio_exact']) for g in groups.values()),F())*1000/len(groups);ceiling=sum((F(g['maximum']['ratio_exact']) for g in groups.values()),F())*1000/len(groups);sampler=base.reference_bootstrap if audit else base.bootstrap;lower=sampler(minimum,1515000);upper=sampler(maximum,1515000);assert lower['indices']==upper['indices'] and all(a<=b+1e-10 for a,b in zip(lower['draws'],upper['draws'],strict=True))
    assert abs(lower['summary']['mean']-float(floor))<1e-10 and abs(upper['summary']['mean']-float(ceiling))<1e-10
    outcome='WITNESS_CHOICE_ROBUST_BODY_FLOOR' if floor>5 and lower['summary']['low']>1e-9 else 'WITNESS_CHOICE_CAN_ERASE_BODY_RESIDUAL' if floor<=0 else 'UNRESOLVED_WITNESS_CHOICE_MARGIN'
    result=data|dict(outcome=outcome,groups=groups,floor_exact=str(floor),ceiling_exact=str(ceiling),floor=float(floor),ceiling=float(ceiling),floor_bootstrap=lower,ceiling_bootstrap=upper,pure_matched_means={v:dict(exact=str(sum(xs,F())*1000/len(xs)),mean=float(sum(xs,F())*1000/len(xs))) for v,xs in pure.items()})
    return result,work


def evaluate(saved,audit,budget,checkpoint):
    split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];indexes={v:project(saved['views'][v],v,split,folds,audit,budget) for v in base.VIEWS};assert sum(len(xs) for xs in indexes.values())==2257 and sum(r['tail_words'] for xs in indexes.values() for r in xs.values())==17676;data=align(indexes)
    if not data['support']['passes']:return data|dict(outcome='UNASSESSABLE_ALIGNMENT_SUPPORT'),[]
    return analyze(data,audit,budget,checkpoint)


def selfcheck(audit):
    checks=core.selfcheck(audit);features=[dict(word_digest=sha256(str(i).encode()).hexdigest(),length=2,flags=f) for i,f in enumerate((0,2,3,1))];row=dict(source_index=0,locus='f8r.1',page='f8r',group='owned',fold=0,states=[0,1,2,0,3],lengths=[2]*5,tail_digest=sha256(b'owned').hexdigest());view=dict(rows=[row],features=features,expected_rows=[list(map(str,old.core.expected(row,[f['flags'] for f in features],False)))])
    split={'owned':dict(split='train',pages=['f8r'])};folds={'owned':0};indexes={v:project(view,v,split,folds,audit,lambda:None) for v in base.VIEWS};data=align(indexes);result,work=analyze(data,audit,lambda:None,lambda r:None);assert result['floor_exact']==result['ceiling_exact'];prior.strict_compare(result,json.loads(encode(result)))
    bad=json.loads(json.dumps(indexes));bad[base.VIEWS[1]][row['locus']]['fold']=1
    try:align(bad)
    except AssertionError:pass
    else:raise AssertionError('conflicting alignment accepted')
    partial={v:dict(xs) for v,xs in indexes.items()};partial[base.VIEWS[1]]={};assert len(align(partial)['unmatched'][base.VIEWS[0]])==1
    try:project(view,base.VIEWS[0],{'owned':dict(split='validation',pages=['f8r'])},folds,audit,lambda:None)
    except AssertionError:pass
    else:raise AssertionError('protected role accepted')
    return checks|dict(source_fraction_recomputed=True,identity_alignment_refused=True,missing_not_zero=True,
                       paired_bootstrap_envelope=True,owned_pipeline_roundtrip=True,protected_role_refused=True)


def main(audit,preflight):
    checks=selfcheck(audit)
    if preflight:print(json.dumps(checks));return
    ph='auditor' if audit else 'producer';reg=base.load(REG);path=source(ph);assert reg['sources'][ph]=={path:SOURCE[ph]} and checks==reg['scientific_checks'] and all(base.sha(p)==h for p,h in reg['bindings'].items());assert base.load('results/E1504/auditor_complete.json')['status']=='AUDIT_PASS'
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1515.py','tools/E1515_math.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,source=path,sha256=SOURCE[ph]));start=time.monotonic()
    def budget():assert time.monotonic()-start<120,'TIME_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            journal.write(json.dumps(dict(path=path,sha256=SOURCE[ph]))+'\n');journal.flush();saved=json.loads(archive.read_once(path,SOURCE[ph],cap=8*1024**2))
            def checkpoint(row):progress.write(encode(row).decode());progress.flush();assert progress.tell()<16*1024**2
            result,work=evaluate(saved,audit,budget,checkpoint)
        budget();maximum=None
        if audit:
            receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={OUT+'/producer.json.gz':base.sha(OUT+'/producer.json.gz')};maximum=prior.strict_compare(result,base.readgz(OUT+'/producer.json.gz'))
        assert len(encode(result))<32*1024**2;output=OUT+f'/{ph}.json.gz';base.write(output,result,True);receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,outputs={output:base.sha(output)},seconds=time.monotonic()-start,maximum_audit_delta=maximum,optimizer_work=work);base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps({k:v for k,v in receipt.items() if k!='optimizer_work'}))
    except BaseException as error:
        base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--preflight' in sys.argv)
