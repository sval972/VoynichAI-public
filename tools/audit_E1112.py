"""Independent E1112 source/count/density/bootstrap and full generation audit."""
import gzip,hashlib,json,random,sys,time
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import fsum,log2

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.E1112_word_oracle import OracleModel,OracleCensor,S,END
MODELS=('RAW','RAW_QY','WORD_Q','LOCAL_Q')
PAIRS={'local_over_rawqy':('RAW_QY','LOCAL_Q'),'local_over_word':('WORD_Q','LOCAL_Q'),'local_over_raw':('RAW','LOCAL_Q')}

def load(path):return json.loads((ROOT/path).read_text(encoding='utf-8-sig'))
def sha(path):return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
def gzload(path):
    with gzip.open(ROOT/path,'rt',encoding='utf-8') as handle:return json.load(handle)
def bits(p):p=F(p);return log2(p.denominator)-log2(p.numerator)

def prior_snapshot(records,alphabet,forbidden):
    zero=defaultdict(Counter);one=defaultdict(Counter);two=defaultdict(Counter);words=defaultdict(Counter);total=0
    for word,role in records:
        assert word and word[0]!=forbidden;words[role][word]+=1
        padded=(S,S,*word,END)
        for i in range(2,len(padded)):
            unit=padded[i];zero[role][unit]+=1;one[role,padded[i-1]][unit]+=1
            two[role,padded[i-2:i]][unit]+=1;total+=1
    return dict(lm=dict(alphabet=list(alphabet),forbidden_first=forbidden,total=total,
        c0=[dict(role=r,counts=dict(c)) for r,c in sorted(zero.items())],
        c1=[dict(role=r,previous=u,counts=dict(c)) for (r,u),c in sorted(one.items())],
        c2=[dict(role=r,context=list(state),counts=dict(c)) for (r,state),c in sorted(two.items())]),
        words=[dict(role=r,entries=[[list(w),n] for w,n in sorted(c.items())]) for r,c in sorted(words.items())])

def rebuilt_model(rows,alphabet,q,y):
    original=[(r['word'],r['role']) for r in rows];canonical=[]
    roleq=defaultdict(Counter);wordq=defaultdict(Counter);localq=defaultdict(Counter);rawqy=defaultdict(Counter)
    for r in rows:
        word=r['word'];role=r['role'];b=r['previous_end']==y
        rawqy[role,b][word[0]==q]+=1
        if word[0]!=q:base=word;flag=False
        elif len(word)>1 and word[1]!=q:base=word[1:];flag=True
        else:continue
        canonical.append((base,role));roleq[role][flag]+=1;wordq[role,base[0]][flag]+=1;localq[role,base[0],b][flag]+=1
    return dict(q_unit=q,y_unit=y,raw=prior_snapshot(original,alphabet,None),base=prior_snapshot(canonical,alphabet,q),
        roleq=[dict(role=r,counts={str(int(flag)):n for flag,n in c.items()}) for r,c in sorted(roleq.items())],
        wordq=[dict(role=r,first=f,counts={str(int(flag)):n for flag,n in c.items()}) for (r,f),c in sorted(wordq.items())],
        localq=[dict(role=r,first=f,b=b,counts={str(int(flag)):n for flag,n in c.items()}) for (r,f,b),c in sorted(localq.items())],
        rawqy=[dict(role=r,b=b,counts={str(int(flag)):n for flag,n in c.items()}) for (r,b),c in sorted(rawqy.items())])

def check_score_summary(rows,saved):
    groups=[]
    for group in sorted({r['group'] for r in rows}):
        selected=[r for r in rows if r['group']==group]
        losses={m:fsum(bits(r['p'][m]) for r in selected)/len(selected) for m in MODELS}
        gains={name:losses[a]-losses[b] for name,(a,b) in PAIRS.items()}
        groups.append(dict(group=group,fold=selected[0]['fold'],n=len(selected),losses=losses,gains=gains))
    assert saved['groups']==groups and saved['n']==len(rows)
    for name in MODELS:
        assert abs(fsum(bits(r['p'][name]) for r in rows)/len(rows)-saved['token_losses'][name])<1e-10
        assert abs(fsum(g['losses'][name] for g in groups)/len(groups)-saved['group_losses'][name])<1e-10
    rng=random.Random(1112);values={name:[] for name in PAIRS}
    for _ in range(2000):
        chosen=[groups[rng.randrange(len(groups))] for _ in groups]
        for name in PAIRS:values[name].append(fsum(g['gains'][name] for g in chosen)/len(groups))
    for name,(a,b) in PAIRS.items():
        ordered=sorted(values[name]);original=saved['gains'][name]
        assert abs(fsum(g['gains'][name] for g in groups)/len(groups)-original['equal_group'])<1e-10
        assert abs(fsum(bits(r['p'][a])-bits(r['p'][b]) for r in rows)/len(rows)-original['token'])<1e-10
        for field,q in (('low',.025),('high',.975)):
            index=q*1999;i=int(index);value=ordered[i]+(index-i)*(ordered[i+1]-ordered[i])
            assert abs(value-original[field])<1e-10

def main():
    start=time.monotonic();reg=load('data/metadata/E1112_preregistration.json')
    for bindings in (reg['bindings'],load('data/metadata/E1112_code_freeze.json')['bindings'],
                     load('results/E1112/production_output_freeze.json')['bindings']):
        for path,h in bindings.items():assert sha(path)==h,path
    output=ROOT/'results/E1112/v1/audit.json';assert not output.exists()
    auditfreeze=ROOT/'data/metadata/E1112_audit_freeze.json';assert not auditfreeze.exists()
    auditfreeze.write_text(json.dumps(dict(bindings={p:sha(p) for p in ('tools/audit_E1112.py','tools/E1112_word_oracle.py',
        'tests/test_E1112_word_oracle.py')},oracle_source_free_qualification=True),indent=2)+'\n',encoding='utf-8')
    split=load('data/metadata/folio_split.json');folds=load('data/metadata/E005_development_folds.json')['folds']
    membership=load('results/E030/v1/memberships.json');source=[]
    with gzip.open(ROOT/'results/E030/v1/records.jsonl.gz','rt',encoding='utf-8') as handle:
        for index,line in enumerate(handle):
            r=json.loads(line);assert r['split']==split[r['folio_group']]['split']=='train'
            assert r['page'] in split[r['folio_group']]['pages']
            if r['view'] in ('ZL|strict-v1','IT|strict-v1'):source.append((index,r))
    summary=load('results/E1112/v1/summary.json');probabilities_checked=0;words_checked=0;batches=0;details=[]
    for k,saved in enumerate(summary['configurations']):
        config=saved['configuration'];witness,rep=config.split('_')
        alphabet=tuple('abcdefghijklmnopqrstuvxyz') if rep=='EVA' else tuple(r['unit'] for r in
            load('results/E712/v1/'+witness+'_strict-v1_native_STA/analysis.json')['preferences'])
        q,y=('q','y') if rep=='EVA' else ('D1','A2')
        selected=sorted([(i,r) for i,r in source if r['view']==witness+'|strict-v1'],key=lambda pair:pair[1]['locus_id'])
        assert [r['locus_id'] for _,r in selected]==sorted(membership[witness+'|strict-v1|native'])
        lines=[];events=[];native=defaultdict(list)
        for index,r in selected:
            words=[tuple(w) for w in (r['tokens'] if rep=='EVA' else r['units'])];fold=folds[r['folio_group']]
            assert len(words)>=3 and all(words)
            lines.append(dict(source_index=index,locus=r['locus_id'],page=r['page'],group=r['folio_group'],fold=fold,words=words))
            for i in range(1,len(words)):
                role='SECOND' if i==1 else ('LAST' if i+1==len(words) else 'INTERIOR')
                row=dict(source_index=index,locus=r['locus_id'],page=r['page'],group=r['folio_group'],fold=fold,
                    index=i,word=words[i],previous_end=words[i-1][-1],role=role)
                events.append(row);native[row['group']].append(row['word'])
        allscored=[];generations={(m,r):[] for m in MODELS for r in range(2)}
        for fold in range(5):
            fitting=[r for r in events if r['fold']!=fold];evaluation=[r for r in events if r['fold']==fold]
            assert not {r['group'] for r in fitting}&{r['group'] for r in evaluation}
            stored=gzload('results/E1112/v1/'+config+f'/model_fold{fold}.json.gz')
            rebuilt=rebuilt_model(fitting,alphabet,q,y)
            assert {key:stored[key] for key in rebuilt}==rebuilt
            assert stored['n_fit']==len(fitting) and stored['n_evaluation']==len(evaluation)
            assert stored['fit_groups']==sorted({r['group'] for r in fitting})
            assert stored['evaluation_groups']==sorted({r['group'] for r in evaluation})
            model=OracleModel(rebuilt)
            fitdetail=saved['fit_details'][fold]
            assert fitdetail['unsupported_fitting_channel']==len(fitting)-sum(sum(r['counts'].values()) for r in rebuilt['roleq'])
            for name,prior in (('raw',rebuilt['raw']),('base',rebuilt['base'])):
                n=prior['lm']['total'];bound=F(1,10*n+len(alphabet)+1)*F(20,n+20)**2
                assert fitdetail[name+'_EOS_lower_bound']==str(bound)
                assert fitdetail[name+'_vocabulary']==sum(len(r['entries']) for r in prior['words'])
                assert fitdetail[name+'_lm_order2_rows']==len(prior['lm']['c2'])
            for field in ('roleq','wordq','localq','rawqy'):assert fitdetail[field+'_rows']==len(rebuilt[field])
            predictions=gzload('results/E1112/v1/'+config+f'/predictions_fold{fold}.json.gz')
            assert len(predictions)==len(evaluation)
            for row,original in zip(evaluation,predictions):
                for key,value in row.items():assert original[key]==(list(value) if isinstance(value,tuple) else value)
                oracle=model.density(row['word'],row['role'],row['previous_end'])
                assert all(F(original['p'][name])==p for name,p in oracle.items())
                supported=row['word'][0]!=q or (len(row['word'])>1 and row['word'][1]!=q)
                assert original['channel_supported']==supported
                allscored.append(dict(**row,p=oracle,channel_supported=supported));probabilities_checked+=4
            templates=[r for r in lines if r['fold']==fold]
            for mi,name in enumerate(MODELS):
                for repno in range(2):
                    seed=1112000+1000000*k+100000*mi+100*fold+repno;rng=random.Random(seed)
                    records=gzload('results/E1112/v1/'+config+f'/generation_fold{fold}_{name}_{repno}.json.gz')
                    assert len(records)==len(templates)
                    for template,record in zip(templates,records):
                        previous=template['words'][0];generated=[];censor=None
                        for i in range(1,len(template['words'])):
                            role='SECOND' if i==1 else ('LAST' if i+1==len(template['words']) else 'INTERIOR')
                            try:word=model.sample(name,rng,role,previous[-1])
                            except OracleCensor as error:
                                censor=dict(index=i,stage=error.stage,prefix=list(error.prefix),next_unit=error.next_unit,
                                    full_word=list(error.full_word) if error.full_word is not None else None,
                                    remaining_slots_in_line=len(template['words'])-i)
                                break
                            generated.append(list(word));previous=word;words_checked+=1
                        expected=dict(source_index=template['source_index'],locus=template['locus'],page=template['page'],
                            group=template['group'],fold=fold,seed=seed,generated_words=generated,censor=censor,
                            first_supplied_sha256=hashlib.sha256(json.dumps(template['words'][0],separators=(',',':')).encode()).hexdigest())
                        assert record==expected
                        generations[name,repno].append(dict(expected,first_supplied=template['words'][0]))
                    batches+=1
            assert time.monotonic()-start<reg['phase_seconds']
            print('audit',config,'fold',fold,'complete',round(time.monotonic()-start,2),flush=True)
        check_score_summary(allscored,saved)
        assert saved['unsupported_channel_targets']==sum(not r['channel_supported'] for r in allscored)
        for name in MODELS:
            for repno in range(2):
                records=generations[name,repno];counts=Counter();wordsbygroup=defaultdict(list);censors=[]
                for record in records:
                    previous=record['first_supplied']
                    if record['censor']:censors.append(dict(locus=record['locus'],group=record['group'],**record['censor']))
                    for word in record['generated_words']:
                        word=tuple(word);counts[previous[-1]==y,word[0]==q]+=1
                        wordsbygroup[record['group']].append(word);previous=word
                rates={str(b):F(counts[b,True],sum(n for (flag,qflag),n in counts.items() if flag==b))
                       if sum(n for (flag,qflag),n in counts.items() if flag==b) else None for b in (False,True)}
                groups=[]
                for group in sorted(native):
                    words=wordsbygroup[group];n=len(words);native_r=1-len(set(native[group]))/len(native[group]);r=1-len(set(words))/n if n else None
                    groups.append(dict(group=group,n=n,expected_n=len(native[group]),types=len(set(words)),reuse=r,
                        native_reuse=native_r,absolute_error=abs(r-native_r) if r is not None else None))
                expected=dict(q_counts=[dict(previous_y=b,q=flag,n=n) for (b,flag),n in sorted(counts.items())],
                    q_rates={key:float(p) if p is not None else None for key,p in rates.items()},
                    q_delta=float(rates['True'])-float(rates['False']) if all(p is not None for p in rates.values()) else None,
                    groups=groups,censors=censors,
                    mean_absolute_reuse_error=fsum(g['absolute_error'] for g in groups)/len(groups) if all(g['absolute_error'] is not None for g in groups) else None,
                    complete=not censors and all(g['n']==g['expected_n'] for g in groups))
                assert expected==saved['generation'][name][repno]
        complete=all(m['complete'] for values in saved['generation'].values() for m in values)
        gen=saved['generation']
        qsupport=complete and all(gen['LOCAL_Q'][r]['q_delta'] is not None and gen['WORD_Q'][r]['q_delta'] is not None and
            gen['LOCAL_Q'][r]['q_delta']>0 and gen['LOCAL_Q'][r]['q_delta']>gen['WORD_Q'][r]['q_delta'] for r in range(2))
        reuse=complete and sum(m['mean_absolute_reuse_error'] for m in gen['LOCAL_Q'])/2<=sum(m['mean_absolute_reuse_error'] for m in gen['RAW_QY'])/2+.02
        primary=saved['gains']['local_over_rawqy']['equal_group']>.01 and saved['gains']['local_over_rawqy']['low']>0
        secondary=saved['gains']['local_over_word']['equal_group']>0
        assert (saved['primary'],saved['secondary'],saved['generation_complete'],saved['q_generation_support'],saved['recurrence_support'])==(primary,secondary,complete,qsupport,reuse)
        details.append(dict(configuration=config,n=len(allscored),groups=len(saved['groups'])))
    complete=all(s['generation_complete'] for s in summary['configurations'])
    joint=all(s['primary'] and s['secondary'] and s['q_generation_support'] and s['recurrence_support'] for s in summary['configurations'])
    assert summary['outcome']==('GENERATION_UNASSESSABLE' if not complete else ('JOINT_SUPPORTED' if joint else 'JOINT_NOT_SUPPORTED'))
    result=dict(passed=True,seconds=time.monotonic()-start,configurations=details,exact_full_word_probabilities=probabilities_checked,
        generated_words_replayed=words_checked,generation_batches=batches,bootstrap_contrast_draws=24000,
        no_production_analysis_imports=True,no_protected_text_opened=True)
    output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
