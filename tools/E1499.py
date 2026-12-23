"""Frozen reversal current, exact slot/length reference and group orientation test."""
from hashlib import sha256
import json
from math import fsum
from pathlib import Path
from random import Random
import subprocess
import sys
import time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1491 as prior
from tools import E1499_math as core
base,archive,encode=prior.base,prior.archive,prior.encode
OUT,REG='results/E1499','data/metadata/E1499_registration.json'
PROTOCOL='experiments/E1499_REVERSAL_CURRENT_PROTOCOL.md'


def sources():
    return {phase:{p:h for p,h in prior.prior.sources()[phase].items() if p.endswith('frame.json.gz')}
            for phase in ('producer','auditor')}


def prepare(frame,split,folds,audit):
    checked=base.validate_frame(frame,split,folds,base.ALPHABET);rows=[]
    for row in sorted(frame,key=lambda r:r['source_index']):
        words=row['line'].split(' ')[1:]
        if audit:states=[(1 if w[0]=='q' else 0)+(2 if w[-1]=='y' else 0) for w in words]
        else:states=[int(w.startswith('q'))+2*int(w.endswith('y')) for w in words]
        rows.append({k:row[k] for k in ('source_index','locus','page','group','fold')}|
            dict(states=states,lengths=list(map(len,words)),tail_digest=sha256(encode(words)).hexdigest()))
    table=core.cells(rows);support=core.mobility(rows,table,audit)
    support['passes']=support['opportunities']>=100 and support['opportunity_groups']>=20 and support['mobile_lines']>=30 and support['mobile_groups']>=10
    support.update(lines=checked['lines'],groups=checked['groups'],tail_words=sum(len(r['states']) for r in rows),cells=len(table))
    return rows,table,support


def evaluate(read,audit,budget,checkpoint):
    split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];ready={}
    for v in base.VIEWS:
        ready[v]=prepare(read(f'results/E1165/v1/{v}/frame.json.gz'),split,folds,audit);budget()
        checkpoint(dict(view=v,support=ready[v][2]))
    assert [(d[2]['lines'],d[2]['tail_words'],d[2]['groups']) for d in ready.values()]==[(682,5000,43),(1575,12676,45)]
    if not all(d[2]['passes'] for d in ready.values()):
        return dict(outcome='UNASSESSABLE_SLOT_SUPPORT',views={v:dict(rows=d[0],support=d[2]) for v,d in ready.items()})
    views={}
    for vi,(v,(rows,table,support)) in enumerate(ready.items()):
        actual=core.groups(rows,[r['states'] for r in rows],audit)
        values=core.group_values(actual,audit)
        bootstrap_rows=[dict(group=g,glyphs=xs[3],gain_bits=1000*xs[2]) for g,xs in sorted(actual.items())]
        sampler=base.reference_bootstrap if audit else base.bootstrap
        interval=sampler(bootstrap_rows,1499000+10000*vi)
        refs=[]
        for draw in range(199):
            budget();seed=1499000+10000*vi+draw;states=core.draw(rows,table,seed,audit)
            # An independently counted cell projection protects the conditional law.
            for slots in table.values():
                assert sorted(rows[i]['states'][j] for i,j in slots)==sorted(states[i][j] for i,j in slots)
            gs=core.groups(rows,states,audit)
            assert gs.keys()==actual.keys() and all(gs[g][3:]==actual[g][3:] for g in gs)
            item=dict(seed=seed,hash=sha256(encode([[r['source_index'],s] for r,s in zip(rows,states,strict=True)])).hexdigest(),groups=gs,mean=core.mean(gs,audit))
            refs.append(item);checkpoint(dict(view=v,reference_draw=draw,**item))
        means=[x['mean'] for x in refs];point=core.mean(actual,audit)
        views[v]=dict(rows=[r|dict(current_parts=list(core.parts(r['states'],audit))) for r in rows],support=support,
            observed_groups=actual,group_values=values,observed_mean=point,bootstrap=interval,references=refs,
            reference_summary=dict(mean=fsum(means)/199,low=min(means),high=max(means),at_least_original=sum(x>=point for x in means),at_most_original=sum(x<=point for x in means)))
    union=sorted({g for d in views.values() for g in d['group_values']});flips=[]
    for draw in range(9999):
        budget();seed=1599000+draw;rng=Random(seed)
        signs=[rng.choice((-1,1)) if audit else 2*rng.randrange(2)-1 for g in union]
        mapping=dict(zip(union,signs,strict=True))
        stats={v:fsum(mapping[g]*x for g,x in d['group_values'].items())/len(d['group_values']) for v,d in views.items()}
        item=dict(seed=seed,hash=sha256(encode(list(zip(union,signs,strict=True)))).hexdigest(),means=stats);flips.append(item)
        if draw%250==249:checkpoint(dict(orientation_draw=draw,last=item))
    for v,d in views.items():
        means=[x['means'][v] for x in flips];point=d['observed_mean']
        d['orientation_summary']=dict(positive_tail=(1+sum(x>=point for x in means))/10000,
            negative_tail=(1+sum(x<=point for x in means))/10000,mean=fsum(means)/9999,low=min(means),high=max(means))
    def qualifies(sign):
        for d in views.values():
            s=d['bootstrap']['summary'];r=d['reference_summary'];p=d['orientation_summary']
            if sign==1:
                if not (s['mean']>5 and s['low']>0 and r['at_least_original']==0 and s['mean']-r['mean']>5 and p['positive_tail']<=.01):return False
            elif not (s['mean']< -5 and s['high']<0 and r['at_most_original']==0 and r['mean']-s['mean']>5 and p['negative_tail']<=.01):return False
        return True
    outcome='DIRECTED_CURRENT_EXCESS' if qualifies(1) else 'REVERSE_CURRENT_EXCESS' if qualifies(-1) else 'UNRESOLVED'
    return dict(outcome=outcome,views=views,orientation_groups=union,orientation_flips=flips)


def selfcheck(audit):
    checks=core.selfcheck(audit)
    frame=[dict(source_index=i,locus=f'f8r.{i+1}',page='f8r',group='owned',fold=0,line='o qy ay qa',K=4,glyphs=7) for i in range(3)]
    split={'owned':dict(split='train',pages=['f8r'])};folds={'owned':0}
    rows,table,support=prepare(frame,split,folds,audit)
    assert rows[0]['states']==[3,2,1] and rows[0]['lengths']==[2,2,2]
    assert not support['passes'] and support['tail_words']==9
    poisoned=[dict(r,analysis_role='val') for r in frame]
    try:prepare(poisoned,split,folds,audit)
    except AssertionError:pass
    else:raise AssertionError('protected role was not refused')
    assert all(len(r['states'])==3 for r in rows)
    return checks|dict(actual_first_word_omitted=True,protected_role_refused=True,support_gate=True)


def main(audit,preflight):
    checks=selfcheck(audit);reg=base.load(REG);phase='auditor' if audit else 'producer';allowed=reg['sources'][phase]
    assert allowed==sources()[phase] and checks==reg['scientific_checks']
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    if preflight:print(phase+': reversal-current scientific checks pass; no native reads');return
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1]
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,'tools/E1499.py','tools/E1499_math.py',PROTOCOL):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{phase}_started.json',dict(sources=allowed,freeze_commit=freeze));start=time.monotonic();consumed=[]
    def budget():assert time.monotonic()-start<120
    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{phase}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(path):
                budget();assert path in allowed and path not in consumed
                journal.write(json.dumps(dict(path=path,sha256=allowed[path]))+'\n');journal.flush();consumed.append(path)
                return json.loads(archive.read_once(path,allowed[path],cap=4*1024**2))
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
        receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,
            sources_consumed=consumed,outputs={output:base.sha(output)},archive_bytes=len(raw),seconds=time.monotonic()-start,maximum_audit_delta=maximum)
        base.write(OUT+f'/{phase}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as error:
        base.write(OUT+f'/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--preflight' in sys.argv)
