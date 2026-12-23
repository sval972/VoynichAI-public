"""Exact slot-conditioned sharing of a fixed parsed interior block."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from math import fsum
from pathlib import Path
import subprocess
import sys
import time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1491 as prior
from tools import E1502 as config
from tools import E1503_math as core
base,archive,encode=prior.base,prior.archive,prior.encode
OUT,REG='results/E1503','data/metadata/E1503_registration.json'
PROTOCOL='experiments/E1503_INTERIOR_COHERENCE_PROTOCOL.md'


def sources():return {ph:{p:h for p,h in paths.items() if p.endswith('frame.json.gz')}|{config.STRUCTURE:config.STRUCTURE_HASH} for ph,paths in prior.prior.sources().items()}


def prepare(frame,split,folds,structure,count_structure,audit,budget=lambda:None):
    checked=base.validate_frame(frame,split,folds,base.ALPHABET)
    words=sorted({w for r in frame for w in r['line'].split(' ')[1:]});index={w:i for i,w in enumerate(words)};features=[];saved=[]
    for w in words:
        budget();spans=structure.parse(w);counts=count_structure.parse(w)
        if spans is None:assert counts is None
        else:
            projection=Counter()
            for nt,i,start,end,n in spans:projection[nt,i]+=n
            assert tuple((nt,i,n) for (nt,i),n in sorted(projection.items()))==counts
        f=core.feature(w,structure);features.append(f)
        saved.append(dict(word_digest=sha256(w.encode()).hexdigest(),word_length=len(w),reason=f['reason'],
            block_digest=sha256(f['block'].encode()).hexdigest() if f['block'] is not None else None,
            spans=[list(s) for s in f['spans']]))
    rows=[]
    for r in sorted(frame,key=lambda r:r['source_index']):
        tail=r['line'].split(' ')[1:]
        rows.append({k:r[k] for k in ('source_index','locus','page','group','fold')}|
            dict(states=[index[w] for w in tail],lengths=list(map(len,tail)),tail_digest=sha256(encode(tail)).hexdigest()))
    event=core.predicate(words,features,audit);table=core.shuffle.cells(rows);support=core.mobility(rows,table,features,event,audit)
    support.update(lines=checked['lines'],groups=checked['groups'],tail_words=sum(len(r['states']) for r in rows),word_types=len(words),cells=len(table),
        feature_reasons=dict(Counter(features[i]['reason'] for r in rows for i in r['states'])))
    support['passes']=support['opportunities']>=100 and support['opportunity_groups']>=20 and support['mobile_lines']>=30 and support['mobile_groups']>=10
    return dict(rows=rows,words=words,features=features,saved_features=saved,event=event,table=table,support=support)


def evaluate(read,audit,budget,checkpoint):
    g=read(config.STRUCTURE);structure=core.SpanStructure(g['rules'],g['root'],audit);count_structure=core.prior.Structure(g['rules'],g['root'],audit)
    old=base.load('data/metadata/E1495_compile_registration.json');receipt=base.load('results/E1495/compile_complete.json')
    assert old['source_sha256']==config.STRUCTURE_HASH and receipt['structurally_unambiguous'] is True
    assert len(g['rules'])==32 and sum(map(len,g['rules'].values()))==96 and core.UNIT in g['rules']
    assert structure.derivations[g['root']]==g['derivation_counts'][g['root']]==receipt['distinct_words_including_epsilon']==143124560075240085012
    assert list(structure.bounds[g['root']])==[0,48]
    split=base.load('data/metadata/folio_split.json');folds=base.load('data/metadata/E005_development_folds.json')['folds'];ready={}
    for v in base.VIEWS:
        ready[v]=prepare(read(f'results/E1165/v1/{v}/frame.json.gz'),split,folds,structure,count_structure,audit,budget)
        checkpoint(dict(view=v,support=ready[v]['support']))
    assert [(d['support']['lines'],d['support']['tail_words'],d['support']['groups']) for d in ready.values()]==[(682,5000,43),(1575,12676,45)]
    if not all(d['support']['passes'] for d in ready.values()):return dict(outcome='UNASSESSABLE_INTERIOR_SUPPORT',views={v:dict(rows=d['rows'],features=d['saved_features'],support=d['support']) for v,d in ready.items()})
    views={}
    for vi,(v,d) in enumerate(ready.items()):
        rows,features,event,table=[d[k] for k in ('rows','features','event','table')]
        actual=core.groups(rows,[r['states'] for r in rows],features,event,audit)
        expected,expected_rows=core.exact_expectation(rows,table,event,audit,budget)
        data=[dict(group=g,glyphs=xs[1],gain_bits=float(1000*(Fraction(xs[0])-expected[g]))) for g,xs in sorted(actual.items())]
        sampler=base.reference_bootstrap if audit else base.bootstrap;resampled=sampler(data,1503000+10000*vi)
        references=[]
        for draw in range(199):
            budget();seed=1503000+10000*vi+draw;states=core.shuffle.draw(rows,table,seed,audit)
            for slots in table.values():assert sorted(rows[i]['states'][j] for i,j in slots)==sorted(states[i][j] for i,j in slots)
            groups=core.groups(rows,states,features,event,audit)
            assert groups.keys()==actual.keys() and all(groups[g][1]==actual[g][1] and groups[g][3]==actual[g][3] for g in groups)
            item=dict(seed=seed,hash=sha256(encode([[r['source_index'],s] for r,s in zip(rows,states,strict=True)])).hexdigest(),groups=groups,rate=core.rate(groups,audit))
            references.append(item);checkpoint(dict(view=v,draw=draw,**item))
        point=core.rate(actual,audit);rates=[x['rate'] for x in references]
        exact=fsum(1000*float(expected[g])/xs[1] for g,xs in sorted(actual.items()))/len(actual)
        assert abs(point-exact-resampled['summary']['mean'])<1e-10
        views[v]=dict(rows=rows,features=d['saved_features'],support=d['support'],observed_groups=actual,
            expected_groups={g:str(x) for g,x in expected.items()},expected_rows=expected_rows,observed_rate=point,exact_expected_rate=exact,
            delta_bootstrap=resampled,references=references,reference_summary=dict(mean=fsum(rates)/199,low=min(rates),high=max(rates),
                at_least_original=sum(x>=point for x in rates),at_most_original=sum(x<=point for x in rates)))
    def qualifies(sign):
        for d in views.values():
            s=d['delta_bootstrap']['summary'];r=d['reference_summary']
            if sign==1:
                if not (s['mean']>1 and s['low']>0 and r['at_least_original']==0):return False
            elif not (s['mean']< -1 and s['high']<0 and r['at_most_original']==0):return False
        return True
    return dict(outcome='INTERIOR_REUSE_EXCESS' if qualifies(1) else 'INTERIOR_AVOIDANCE' if qualifies(-1) else 'UNRESOLVED',views=views)


def selfcheck(audit):
    checks=core.selfcheck(audit)
    frame=[dict(source_index=0,locus='f8r.1',page='f8r',group='owned',fold=0,line='o aa qaaq',K=3,glyphs=7)]
    split={'owned':dict(split='train',pages=['f8r'])};folds={'owned':0}
    rules={'NormalWord':[['Crust','MantleCore','Crust'],[]],'Crust':[['q'],[]],'MantleCore':[['A','A']],'A':[['a'],['b']]}
    d=prepare(frame,split,folds,core.SpanStructure(rules,'NormalWord',audit),core.prior.Structure(rules,'NormalWord',audit),audit)
    assert not d['support']['passes'] and d['support']['tail_words']==2 and d['support']['opportunities']==1
    try:base.validate_frame([dict(frame[0],analysis_role='val')],split,folds,base.ALPHABET)
    except AssertionError:pass
    else:raise AssertionError('protected role refused')
    return checks|dict(actual_first_word_omitted=True,all_source_denominators_retained=True,protected_role_refused=True,frozen_support_gate=True)


def main(audit,preflight):
    checks=selfcheck(audit);reg=base.load(REG);phase='auditor' if audit else 'producer';allowed=reg['sources'][phase]
    assert allowed==sources()[phase] and checks==reg['scientific_checks']
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    if preflight:print(phase+': interior-coherence scientific checks pass; no native reads');return
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1]
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,'tools/E1503.py','tools/E1503_math.py',PROTOCOL):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{phase}_started.json',dict(sources=allowed,freeze_commit=freeze))
    start=time.monotonic();consumed=[]
    def budget():assert time.monotonic()-start<180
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
