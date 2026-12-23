"""Exact E1491 transport, using frozen TRAIN counts and existing narrow authority."""
from collections import Counter,defaultdict
from fractions import Fraction
from hashlib import sha256
import io
import json
from math import exp,fsum,log
from pathlib import Path
import subprocess
import sys
import time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1491 as science
from tools import E1481 as original
base,archive,encode=science.base,science.archive,science.encode
scope=original.scope
GRANT=original.GRANT
OUT='results/E1492'
TRAIN_REG='data/metadata/E1492_train_registration.json'
VAL_REG='data/metadata/E1492_registration.json'
AUTH='data/metadata/E1492_standing_authority_application.json'
PROTOCOL='experiments/E1492_LEXICAL_PROFILE_VAL_TRANSPORT_PROTOCOL.md'
OLD_HASH='b80fb4ba0cc4c67317472bccbd8cc08bd62ac5442d37de5cfdb5c050868328fa'


def model_path(phase):return OUT+f'/TRAIN_{phase}.json.gz'
def old_path(phase):return f'results/E1481/TRAIN_{phase}.json.gz'


def validate_groups(model,split,grant):
    for bundle in model['views'].values():
        groups=set(bundle['train_groups'])
        assert groups and not groups.intersection(grant['groups'])
        assert all(split[g]['split']=='train' for g in groups)
        assert {r['group'] for r in bundle['identities']}==groups
        assert all(r['page'] in split[r['group']]['pages'] for r in bundle['identities'])
        assert all(set(gs)<=groups for gs in bundle['class_groups'].values())
        assert bundle['support']['passes']


def frozen_lexical(q,bundle,audit):
    lex=science.Lexical.__new__(science.Lexical)
    lex.q,lex.probability,lex.log_priors,lex.alphabet,lex.audit=q,q.probability,q.log_priors,q.alphabet,audit
    classes={z:Counter(bundle['classes'][z]) for z in ('A','B')}
    vocabulary=sorted(set(classes['A'])|set(classes['B']))
    lex.ratios={w:Fraction(2*classes['A'][w]+1,2*classes['B'][w]+1) for w in vocabulary}
    lex.odds={w:log(float(lex.ratios[w])) for w in vocabulary}
    lex.bias=bundle['lexical']['bias'];lex.certificate=bundle['lexical']
    masses=[exp(q.word_log(w)) for w in vocabulary];remaining=1-fsum(masses)
    assert remaining>=-1e-12
    remaining=max(0.,remaining)
    sums=[fsum([*(p*exp(science.logsigmoid((lex.odds[w]+lex.bias)*(1 if z==0 else -1))) for w,p in zip(vocabulary,masses,strict=True)),
                  remaining*exp(science.logsigmoid(lex.bias*(1 if z==0 else -1)))]) for z in (0,1)]
    priors=[q.probability,1-q.probability]
    assert max(abs(s-p) for s,p in zip(sums,priors,strict=True))<1e-12
    assert abs(remaining-bundle['lexical']['remaining_Q_mass'])<1e-12
    lex.components=[science.LexComponent(lex,z) for z in (0,1)]
    return lex


def train(read,audit,budget,checkpoint,grant):
    phase='auditor' if audit else 'producer';old=json.loads(read(old_path(phase)))
    split=base.load('data/metadata/folio_split.json');validate_groups(old,split,grant)
    views={}
    for v in science.prior.base.VIEWS:
        budget();b=old['views'][v];q=original.build_model(b,audit)
        lex=science.Lexical(q,{z:Counter(b['classes'][z]) for z in ('A','B')},audit)
        keys=('alphabet','counts','classes','class_groups','class_folds','prior_A_exact','train_groups','identities','support')
        bundle={k:b[k] for k in keys}|dict(lexical=lex.certificate)
        check=frozen_lexical(q,bundle,audit)
        assert abs(check.bias-lex.bias)==0
        views[v]=bundle;checkpoint(dict(view=v,lexical=lex.certificate,support=b['support']))
    return dict(outcome='TRAIN_PARAMETERS',views=views,source_model_sha256=OLD_HASH)


def decide(views):
    def wins(metric,sign=1):
        return all(sign*d['summaries'][s][metric]['mean']>.01 and sign*d['summaries'][s][metric]['low' if sign==1 else 'high']>0 for d in views.values() for s in ('all','novel'))
    return 'TRANSPORTED_GLYPH_ADVANTAGE' if wins('glyph_lexical') and wins('glyph_iid') else 'TRANSPORTED_LEXICAL_ADVANTAGE' if wins('glyph_lexical',-1) and wins('lexical_iid') else 'UNRESOLVED'


def evaluate(read,audit,budget,checkpoint,grant):
    phase='auditor' if audit else 'producer';model=json.loads(read(model_path(phase)))
    split=base.load('data/metadata/folio_split.json');validate_groups(model,split,grant)
    parser=scope.transport.oracle.project if audit else scope.transport.production.project
    ready={}
    for v in base.VIEWS:
        rows=parser(io.BytesIO(read(scope.val_path(v))),grant,split,base.ALPHABET)
        assert (len(rows),sum(r['observed_glyphs'] for r in rows))==original.EXPECTED[v]
        assert {r['group'] for r in rows}==set(grant['groups'])
        ready[v]=rows,original.ready(rows,model['views'][v]['counts'])
    if not all(d['support']['passes'] for _,d in ready.values()):return dict(outcome='UNASSESSABLE_SUPPORT',views={v:d for v,(_,d) in ready.items()})
    views={}
    for vi,(v,(rows,data)) in enumerate(ready.items()):
        bundle=model['views'][v];q=original.build_model(bundle,audit);lex=frozen_lexical(q,bundle,audit)
        strata={s:defaultdict(list) for s in ('all','novel')};records={r['source_index']:r for r in data['records']};maximum=0.
        for row in rows:
            budget();words=row['tail'].split(' ');g=science.prefixes(words,q,audit);l=science.prefixes(words,lex,audit)
            output=records[row['source_index']];gains=[]
            for k,w in enumerate(words):
                values=[(g[k+1]-g[k]-l[k+1]+l[k])/science.prior.LN2,(g[k+1]-g[k])/science.prior.LN2,(l[k+1]-l[k])/science.prior.LN2]
                gains.append(values);strata['all'][row['group']].append(values)
                if output['novel'][k]:strata['novel'][row['group']].append(values)
                marginal=science.prior.prior.logsum(p+c.word_log(w) for p,c in zip(lex.log_priors,lex.components,strict=True))
                maximum=max(maximum,abs(marginal-q.word_log(w)))
            assert max(map(abs,gains[0]))<1e-10
            output['scores']=gains;checkpoint(dict(view=v,source_index=row['source_index'],group=row['group'],words=len(words)))
        assert maximum<1e-10
        views[v]=data|dict(summaries={s:science.summarize(gs,audit,1492000+10000*vi) for s,gs in strata.items()},max_marginal_log_error=maximum,frozen_gate=lex.certificate)
    return dict(outcome=decide(views),views=views,previous_generation_failure_retained=True)


def selfcheck(audit):
    checks=science.selfcheck(audit);grant=base.load(GRANT)
    reg={k:grant[k] for k in ('sources','groups','pages')}|dict(passes_per_file=dict(producer=1,auditor=1))
    auth=reg|dict(status='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY',not_a_new_human_reply=True)
    scope.check_scope(reg,grant,auth)
    bad=reg|dict(groups=grant['groups']+['f57'])
    try:scope.check_scope(bad,grant,auth)
    except AssertionError:pass
    else:raise AssertionError('Expanded protected group admitted')
    toy=dict(views={'owned':dict(train_groups=['owned'],identities=[dict(group='owned',page='f8r')],class_groups={'A':['owned'],'B':[]},support=dict(passes=True))})
    validate_groups(toy,{'owned':dict(split='train',pages=['f8r'])},dict(groups=['val']))
    try:validate_groups(toy,{'owned':dict(split='validation',pages=['f8r'])},dict(groups=['val']))
    except AssertionError:pass
    else:raise AssertionError('Protected model group admitted')
    q=science.prior.MixtureLaw([science.Finite(dict(a=.7,b=.3)),science.Finite(dict(a=.2,b=.8))],Fraction(2,5),audit)
    cs={'A':Counter(a=7,b=1),'B':Counter(a=1,b=8)};lex=science.Lexical(q,cs,audit)
    frozen=frozen_lexical(q,dict(classes=cs,lexical=lex.certificate),audit)
    for word in ('a','b'):
        for c,d in zip(lex.components,frozen.components,strict=True):assert abs(c.word_log(word)-d.word_log(word))<1e-12
    return checks|dict(exact_standing_scope=True,expanded_group_refused=True,protected_model_role_refused=True,frozen_bias_no_refit=True)


def parameters(stage,phase):
    grant=base.load(GRANT)
    if stage=='TRAIN':
        reg=base.load(TRAIN_REG);allowed=reg['sources'][phase]
        assert allowed=={old_path(phase):OLD_HASH}
    else:
        reg=base.load(VAL_REG);auth=base.load(AUTH)
        scope.check_scope(reg,grant,auth)
        assert auth['registration_sha256']==base.sha(VAL_REG) and auth['standing_grant_sha256']==base.sha(GRANT)
        assert auth['question_item_id']==grant['question_item_id'] and auth['models']==reg['models']
        for ph in ('producer','auditor'):
            receipt=base.load(OUT+f'/TRAIN_{ph}_complete.json')
            assert receipt['outcome']=='TRAIN_PARAMETERS' and reg['models'][ph]==receipt['outputs']
        assert base.load(OUT+'/TRAIN_auditor_complete.json')['status']=='AUDIT_PASS'
        allowed=reg['models'][phase]|grant['sources']
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    return reg,grant,allowed


def main(stage,audit,preflight):
    checks=selfcheck(audit);phase='auditor' if audit else 'producer';reg,grant,allowed=parameters(stage,phase)
    assert checks==reg['scientific_checks']
    if preflight:print(stage+'/'+phase+': frozen construction and exact scope passed, no native reads');return
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1]
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (TRAIN_REG if stage=='TRAIN' else VAL_REG,'tools/E1492.py',PROTOCOL):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if stage=='VAL':
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{AUTH}'],cwd=ROOT)).hexdigest()==base.sha(AUTH)
        assert all(base.load('data/metadata/folio_split.json')[g]['split']=='validation' for g in grant['groups'])
    mark=OUT+f'/{stage}_{phase}';base.write(mark+'_started.json',dict(sources=allowed,freeze_commit=freeze))
    start=time.monotonic();consumed=[]
    def budget():assert time.monotonic()-start<600
    try:
        with (ROOT/(mark+'_source_journal.jsonl')).open('x',encoding='utf8') as journal,(ROOT/(mark+'_progress.jsonl')).open('x',encoding='utf8') as progress:
            def read(path):
                budget();assert path in allowed and path not in consumed
                journal.write(json.dumps(dict(path=path,sha256=allowed[path]))+'\n');journal.flush();consumed.append(path)
                return archive.read_once(path,allowed[path],cap=(64 if stage=='VAL' and path in grant['sources'] else 8)*1024**2)
            def checkpoint(record):
                progress.write(encode(record).decode());progress.flush();assert progress.tell()<16*1024**2
            result=(train if stage=='TRAIN' else evaluate)(read,audit,budget,checkpoint,grant)
        assert set(consumed)==set(allowed);budget();maximum=None
        if audit:
            other=OUT+f'/{stage}_producer.json.gz';receipt=base.load(OUT+f'/{stage}_producer_complete.json')
            assert receipt['freeze_commit']==freeze and receipt['outputs']=={other:base.sha(other)}
            maximum=science.strict_compare(result,base.readgz(other))
        raw=encode(result);assert len(raw)<32*1024**2
        output=mark+'.json.gz';base.write(output,result,True)
        receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],stage=stage,freeze_commit=freeze,
             sources_consumed=consumed,outputs={output:base.sha(output)},archive_bytes=len(raw),seconds=time.monotonic()-start,maximum_audit_delta=maximum)
        base.write(mark+'_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as error:
        base.write(mark+'_original_failure.json',dict(error_type=type(error).__name__,error=str(error),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('TRAIN' if '--train' in sys.argv else 'VAL','--audit' in sys.argv,'--preflight' in sys.argv)
