"""Recover allTRAIN counts from owned certificates and fit unchanged q/y law."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1500 as old
from tools import E1481 as counts
base,archive,encode=old.base,old.archive,old.encode
OUT='results/E1507';REG='data/metadata/E1507_registration.json';PROTOCOL='experiments/E1507_FULLTRAIN_CURRENT_PARAMETERS_PROTOCOL.md'
CH='b80fb4ba0cc4c67317472bccbd8cc08bd62ac5442d37de5cfdb5c050868328fa'
MH={'producer':'a6d3bae5d696e4af0a452af20b722a38388c431310a6f2f898b7cd6ebf174897','auditor':'4345c7f1b8b7a60c727cadb251f9e5fcc1e10b99996587bcb45665108b4b96dc'}
def sources(ph):return {f'results/E1481/TRAIN_{ph}.json.gz':CH,f'results/E1500/{ph}.json.gz':MH[ph]}


def recover(bundle,model,audit):
    identities={r['source_index']:r for r in bundle['identities']};keys=('source_index','locus','page','group','fold')
    assert len(identities)==len(bundle['identities'])==len(model['rows'])
    assert {tuple(r[k] for k in keys) for r in identities.values()}=={tuple(r[k] for k in keys) for r in model['rows']}
    assert all(r['word_digest']==identities[r['source_index']]['word_digest'] for r in model['rows'])
    assert set(model['fits'])==set(map(str,range(5))) and {r['fold'] for r in identities.values()}==set(range(5))
    groupfold={}
    for r in identities.values():
        if r['group'] in groupfold:assert groupfold[r['group']]==r['fold']
        groupfold[r['group']]=r['fold']
    assert set(bundle['train_groups'])==set(groupfold)
    assert not set(bundle['class_groups']['A'])&set(bundle['class_groups']['B'])
    result={};cert={}
    for z in ('A','B'):
        gs=set(bundle['class_groups'][z]);assert gs<=set(groupfold)
        expected={(i,j) for i,r in identities.items() if r['group'] in gs for j in range(1,r['tail_words'])}
        seen=Counter();tables=[]
        for f in range(5):
            fit=model['fits'][str(f)];assert fit['fitting_groups'][z]==sorted(g for g in gs if groupfold[g]!=f)
            component=fit['components'][z];events=[tuple(e) for e in component['junction_identities']]
            assert len(events)==len(set(events));target={e for e in expected if identities[e[0]]['fold']!=f};assert set(events)==target
            table=component['table']['input_counts'];assert len(table)==2 and all(len(r)==2 and all(type(n) is int and n>=0 for n in r) for r in table)
            assert sum(map(sum,table))==len(events);tables.append(table);seen.update(events)
        assert set(seen)==expected and all(n==4 for n in seen.values())
        if audit:
            values=[[sum(t[y][q] for t in reversed(tables)) for q in range(2)] for y in range(2)]
        else:
            values=[[0,0],[0,0]]
            for t in tables:
                for y in range(2):
                    for q in range(2):values[y][q]+=t[y][q]
        assert all(n%4==0 for r in values for n in r);table=[[n//4 for n in r] for r in values];assert sum(map(sum,table))==len(expected)
        result[z]=table;cert[z]=dict(events=[list(e) for e in sorted(expected)],multiplicity=4,event_count=len(expected))
    return result,cert


def train(read,audit,budget,checkpoint):
    ph='auditor' if audit else 'producer';full=read(f'results/E1481/TRAIN_{ph}.json.gz');model=read(f'results/E1500/{ph}.json.gz')
    split=base.load('data/metadata/folio_split.json');grant=base.load(counts.GRANT);views={}
    for v in base.VIEWS:
        original=full['views'][v];ks=('alphabet','counts','classes','class_groups','class_folds','prior_A_exact','train_groups','identities','support')
        bundle={k:original[k] for k in ks};groups=set(bundle['train_groups'])
        assert groups and not groups&set(grant['groups']) and all(split[g]['split']=='train' for g in groups)
        assert all(r['page'] in split[r['group']]['pages'] for r in bundle['identities'])
        assert bundle['support']['passes'] and all(x['groups']>=5 and x['folds']>=3 and x['words']>=100 for x in bundle['support']['classes'].values())
        p=Fraction(len(bundle['class_groups']['A'])+1,sum(len(x) for x in bundle['class_groups'].values())+2);assert str(p)==bundle['prior_A_exact']
        junctions,cert=recover(bundle,model['views'][v],audit);assert all(sum(map(sum,t))>=200 for t in junctions.values())
        q=counts.build_model(bundle,audit);components={}
        for z,b in zip(('A','B'),q.components,strict=True):
            budget();py,pq,mass=old.core.masses(b,audit,budget);H,F,table=old.core.fit(junctions[z],py,pq,audit)
            components[z]=dict(mass=mass,table=table);checkpoint(dict(view=v,component=z,status='FULLTRAIN_FIT_COMPLETE',mass=mass,table=table))
        bundle.update(components=components,junctions=junctions,junction_identity_certificates=cert)
        views[v]=bundle
    assert sum(len(b['identities']) for b in views.values())==2257 and sum(sum(b['counts'].values()) for b in views.values())==17676
    return dict(outcome='TRAIN_CURRENT_PARAMETERS',views=views)


def selfcheck(audit):
    checks=old.core.selfcheck(audit)
    rows=[dict(source_index=i,locus=f'f{i+8}r.1',page=f'f{i+8}r',group=f'g{i}',fold=i,line='o ay qa ay',K=4,glyphs=7) for i in range(5)]
    annotations={f'g{i}':'A' if i%2 else 'B' for i in range(5)}
    bundle,_,_=counts.full_counts(rows,annotations,audit);support,data=old.prepare(rows,annotations,audit)
    fake=dict(rows=[{k:r[k] for k in ('source_index','locus','page','group','fold')}|dict(word_digest=sha256(encode(r['line'].split()[1:])).hexdigest()) for r in rows],fits={})
    for f,d in data.items():fake['fits'][str(f)]=dict(fitting_groups=d['groups'],components={z:dict(junction_identities=d['junction_identities'][z],table=dict(input_counts=d['junctions'][z])) for z in ('A','B')})
    recovered,cert=recover(bundle,fake,audit);assert recovered=={'A':[[2,0],[0,2]],'B':[[3,0],[0,3]]}
    poisoned=json.loads(json.dumps(fake));poisoned['fits']['0']['components']['A']['junction_identities'].append([1,1])
    try:recover(bundle,poisoned,audit)
    except AssertionError:pass
    else:raise AssertionError('duplicate identity accepted')
    poisoned=json.loads(json.dumps(fake));poisoned['fits']['0']['components']['A']['table']['input_counts'][0][0]+=1
    try:recover(bundle,poisoned,audit)
    except AssertionError:pass
    else:raise AssertionError('count corruption accepted')
    poisoned=json.loads(json.dumps(fake));table=poisoned['fits']['0']['components']['A']['table']['input_counts'];table[0][0]-=1;table[0][1]+=1
    try:recover(bundle,poisoned,audit)
    except AssertionError:pass
    else:raise AssertionError('nondivisible recovery accepted')
    for change in ('class','fold','digest'):
        poisoned=json.loads(json.dumps(fake))
        if change=='class':poisoned['fits']['0']['fitting_groups']['A']=[]
        elif change=='fold':poisoned['rows'][0]['fold']=1
        else:poisoned['rows'][0]['word_digest']='poison'
        try:recover(bundle,poisoned,audit)
        except AssertionError:pass
        else:raise AssertionError(change+' corruption accepted')
    return checks|dict(full_counts_recovery=True,duplicate_event_refused=True,count_corruption_refused=True,
                       nondivisibility_refused=True,class_fold_digest_corruption_refused=True)


def main(audit,preflight):
    checks=selfcheck(audit)
    if preflight:print(json.dumps(checks));return
    reg=base.load(REG);ph='auditor' if audit else 'producer';allowed=sources(ph)
    assert reg['sources'][ph]==allowed and reg['scientific_checks']==checks and all(base.sha(p)==h for p,h in reg['bindings'].items())
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1507.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{ph}_started.json',dict(freeze_commit=freeze,sources=allowed));start=time.monotonic();consumed=[]
    def budget():assert time.monotonic()-start<180,'TIME_CAP'
    try:
        with (ROOT/OUT/f'{ph}_source_journal.jsonl').open('x',encoding='utf8') as journal,(ROOT/OUT/f'{ph}_progress.jsonl').open('x',encoding='utf8') as progress:
            def read(path):
                assert path in allowed and path not in consumed;consumed.append(path);journal.write(json.dumps(dict(path=path,sha256=allowed[path]))+'\n');journal.flush();budget()
                return json.loads(archive.read_once(path,allowed[path],cap=64*1024**2))
            def checkpoint(row):progress.write(encode(row).decode());progress.flush();assert progress.tell()<16*1024**2
            result=train(read,audit,budget,checkpoint)
        assert set(consumed)==set(allowed);budget();maximum=None
        if audit:
            receipt=base.load(OUT+'/producer_complete.json');assert receipt['freeze_commit']==freeze and receipt['outputs']=={OUT+'/producer.json.gz':base.sha(OUT+'/producer.json.gz')}
            maximum=old.prior.strict_compare(result,base.readgz(OUT+'/producer.json.gz'))
        assert len(encode(result))<32*1024**2;path=OUT+f'/{ph}.json.gz';base.write(path,result,True)
        receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],freeze_commit=freeze,sources_consumed=consumed,outputs={path:base.sha(path)},seconds=time.monotonic()-start,maximum_audit_delta=maximum)
        base.write(OUT+f'/{ph}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as error:
        base.write(OUT+f'/{ph}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--preflight' in sys.argv)
