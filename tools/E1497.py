"""Fixed E1495 score diagnostic at exactly agreed unique TRAIN triples."""
from collections import Counter,defaultdict
from hashlib import sha256
import json
from math import fsum,isfinite
from pathlib import Path
import subprocess
import sys
import time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1491 as prior
base,archive,encode=prior.base,prior.archive,prior.encode
OUT,REG='results/E1497','data/metadata/E1497_registration.json'
PROTOCOL='experiments/E1497_AGREED_NOVEL_GRAMMAR_PROTOCOL.md'


def score_path(phase):return f'results/E1495/{phase}.json.gz'
def sources():
    return {ph:{p:h for p,h in prior.prior.sources()[ph].items() if p.endswith('frame.json.gz')}|
            base.load(f'results/E1495/{ph}_complete.json')['outputs'] for ph in ('producer','auditor')}


def anchors(words,audit):
    triples=[tuple(words[i-1:i+2]) for i in range(1,len(words)-1)]
    if audit:
        frequencies={t:sum(x==t for x in triples) for t in set(triples)}
        unique={t:next(i for i,x in enumerate(triples,1) if x==t) for t,n in frequencies.items() if n==1}
    else:
        frequencies=Counter(triples);unique={t:i for i,t in enumerate(triples,1) if frequencies[t]==1}
    return frequencies,unique


def prepare(frames,scores,split,folds,audit):
    indexes={};score_indexes={};totals={}
    for v,frame in frames.items():
        base.validate_frame(frame,split,folds,base.ALPHABET)
        indexes[v]={r['locus']:r for r in frame};assert len(indexes[v])==len(frame)
        scored={r['source_index']:r for r in scores['views'][v]['rows']};assert len(scored)==len(frame)
        assert set(scored)=={r['source_index'] for r in frame}
        for row in frame:
            saved=scored[row['source_index']];tail=row['line'].split(' ')[1:]
            assert all(saved[k]==row[k] for k in ('source_index','locus','page','group','fold'))
            assert saved['word_digest']==sha256(encode(tail)).hexdigest()
            assert len(tail)==len(saved['novel'])==len(saved['scores'])==len(saved['grammar_membership'])
            assert all(type(x) is bool for x in saved['novel']+saved['grammar_membership'])
            assert all(len(xs)==3 and all(isfinite(x) for x in xs) for xs in saved['scores'])
        score_indexes[v]=scored;totals[v]=sum(len(r['line'].split(' '))-1 for r in frame)
    views=base.VIEWS;assert set(indexes)==set(views)
    reasons={v:Counter() for v in views};pairs={};all_loci=sorted(set(indexes[views[0]])|set(indexes[views[1]]))
    for locus in all_loci:
        found={v:indexes[v].get(locus) for v in views}
        if not all(found.values()):
            for v,row in found.items():
                if row:reasons[v]['missing_other_locus']+=len(row['line'].split(' '))-1
            continue
        left,right=[found[v] for v in views]
        assert all(left[k]==right[k] for k in ('page','group','fold'))
        words={v:r['line'].split(' ') for v,r in found.items()};maps={v:anchors(ws,audit) for v,ws in words.items()}
        for vi,v in enumerate(views):
            other=views[1-vi];row=found[v]
            for i in range(1,len(words[v])):
                if i==len(words[v])-1:reasons[v]['missing_following_neighbor']+=1;continue
                triple=tuple(words[v][i-1:i+2]);frequency,unique=maps[v];opposite_frequency,opposite=maps[other]
                if frequency[triple]!=1:reasons[v]['local_duplicate']+=1;continue
                if triple not in opposite:
                    reasons[v]['counterpart_duplicate' if opposite_frequency.get(triple,0)>1 else 'counterpart_absent']+=1;continue
                j=opposite[triple];saved=score_indexes[v][row['source_index']];partner=score_indexes[other][found[other]['source_index']]
                novel=saved['novel'][i-1] and partner['novel'][j-1]
                reasons[v]['agreed_joint_novel' if novel else 'agreed_not_joint_novel']+=1
                key=(locus,sha256(encode(triple)).hexdigest())
                if key not in pairs:pairs[key]=dict(locus=locus,page=row['page'],group=row['group'],fold=row['fold'],triple_digest=key[1],word_digest=sha256(triple[1].encode()).hexdigest(),joint_novel=novel,witnesses={})
                p=pairs[key];assert p['joint_novel']==novel
                p['witnesses'][v]=dict(source_index=row['source_index'],word_index=i,score=saved['scores'][i-1][0],grammar_member=saved['grammar_membership'][i-1])
    records=[pairs[key] for key in sorted(pairs)]
    for p in records:
        assert set(p['witnesses'])==set(views)
        assert len({r['grammar_member'] for r in p['witnesses'].values()})==1
    assert all(sum(reasons[v].values())==totals[v] for v in views)
    joint=[p for p in records if p['joint_novel']];groups={p['group'] for p in joint}
    return dict(records=records,reasons={v:dict(c) for v,c in reasons.items()},original_tail_words=totals,
        support=dict(agreed_pairs=len(records),joint_novel_pairs=len(joint),joint_novel_groups=len(groups),
                     passes=len(joint)>=200 and len(groups)>=10))


def assess(result,audit):
    if not result['support']['passes']:return result|dict(outcome='UNASSESSABLE_AGREED_NOVEL_SUPPORT')
    joint=[p for p in result['records'] if p['joint_novel']];stats={}
    for v in base.VIEWS:
        groups=defaultdict(list)
        for p in joint:groups[p['group']].append(p['witnesses'][v]['score'])
        values=[dict(group=g,glyphs=len(xs),gain_bits=fsum(xs)) for g,xs in sorted(groups.items())]
        sampler=base.reference_bootstrap if audit else base.bootstrap
        stats[v]=sampler(values,1497000)['summary']
    if all(d['mean']<-.01 and d['high']<0 for d in stats.values()):outcome='AGREED_NOVEL_COST'
    elif all(d['mean']>.01 and d['low']>0 for d in stats.values()):outcome='AGREED_NOVEL_BENEFIT'
    elif all(d['low']>=-.01 and d['high']<=.01 for d in stats.values()):outcome='SMALL_AGREED_GAP'
    else:outcome='UNRESOLVED'
    member=base.VIEWS[0]
    return result|dict(outcome=outcome,summaries=stats,primary_grammar_accepted=sum(p['witnesses'][member]['grammar_member'] for p in joint),primary_grammar_rejected=sum(not p['witnesses'][member]['grammar_member'] for p in joint))


def evaluate(read,audit,budget,checkpoint):
    phase='auditor' if audit else 'producer';scores=read(score_path(phase))
    frames={v:read(f'results/E1165/v1/{v}/frame.json.gz') for v in base.VIEWS}
    budget();result=prepare(frames,scores,base.load('data/metadata/folio_split.json'),base.load('data/metadata/E005_development_folds.json')['folds'],audit)
    assert result['original_tail_words']=={'ZL_EVA':5000,'IT_EVA':12676}
    checkpoint(dict(support=result['support'],reasons=result['reasons']))
    return assess(result,audit)


def selfcheck(audit):
    views=base.VIEWS;frames={};scores=dict(views={})
    for i,v in enumerate(views):
        words=['o','a','b','x'] if i==0 else ['t','o','a','b','x']
        row=dict(source_index=i,locus='f8r.1',page='f8r',group='owned',fold=0,line=' '.join(words),K=len(words),glyphs=sum(map(len,words)))
        frames[v]=[row];tail=words[1:]
        saved={k:row[k] for k in ('source_index','locus','page','group','fold')}|dict(word_digest=sha256(encode(tail)).hexdigest(),novel=[True]*len(tail),grammar_membership=[True]*len(tail),scores=[[-(j+1)/10,0.,0.] for j in range(len(tail))])
        scores['views'][v]=dict(rows=[saved])
    split={'owned':dict(split='train',pages=['f8r'])};folds={'owned':0}
    result=prepare(frames,scores,split,folds,audit);assert result==prepare(frames,scores,split,folds,not audit)
    assert result['support']['joint_novel_pairs']==2 and not result['support']['passes']
    pair=next(p for p in result['records'] if p['witnesses'][views[0]]['word_index']==1)
    assert pair['witnesses'][views[1]]['word_index']==2
    assert pair['witnesses'][views[0]]['score']==-.1 and pair['witnesses'][views[1]]['score']==-.2
    assert result['reasons'][views[1]]['counterpart_absent']==1
    assert result['reasons'][views[0]]['missing_following_neighbor']==1
    scores['views'][views[1]]['rows'][0]['novel'][1]=False
    assert prepare(frames,scores,split,folds,audit)['support']['joint_novel_pairs']==1
    scores['views'][views[1]]['rows'][0]['novel'][1]=True
    assert assess(result,audit)['outcome']=='UNASSESSABLE_AGREED_NOVEL_SUPPORT'
    assert ('o','a','b') not in anchors(['o','a','b','o','a','b','x'],audit)[1]
    try:prepare(frames,scores,{'owned':dict(split='validation',pages=['f8r'])},folds,audit)
    except AssertionError:pass
    else:raise AssertionError('Protected frame role admitted')
    scores['views'][views[0]]['rows'][0]['word_digest']='wrong'
    try:prepare(frames,scores,split,folds,audit)
    except AssertionError:pass
    else:raise AssertionError('Wrong frozen tail digest admitted')
    return dict(shifted_unique_anchor=True,independent_matching=True,duplicate_refused=True,
        correct_score_positions=True,all_denominators_retained=True,protected_role_refused=True,
        frozen_score_digest_required=True,joint_novel_support_gate=True,joint_novel_requires_both=True)


def main(audit,preflight):
    checks=selfcheck(audit);reg=base.load(REG);phase='auditor' if audit else 'producer';allowed=reg['sources'][phase]
    assert allowed==sources()[phase] and checks==reg['scientific_checks']
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    if preflight:print(phase+': frozen-score joins and paired matching checks pass; no native reads');return
    freeze=sys.argv[sys.argv.index('--freeze-commit')+1]
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,'tools/E1497.py',PROTOCOL):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{phase}_started.json',dict(sources=allowed,freeze_commit=freeze))
    start=time.monotonic();consumed=[]
    def budget():assert time.monotonic()-start<120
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
        raw=encode(result);assert len(raw)<32*1024**2
        output=OUT+f'/{phase}.json.gz';base.write(output,result,True)
        receipt=dict(status='AUDIT_PASS' if audit else 'COMPLETE',outcome=result['outcome'],winner=result.get('winner'),freeze_commit=freeze,
            sources_consumed=consumed,outputs={output:base.sha(output)},archive_bytes=len(raw),seconds=time.monotonic()-start,maximum_audit_delta=maximum)
        base.write(OUT+f'/{phase}_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as error:
        base.write(OUT+f'/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),sources_consumed=consumed,remaining_passes_retired=True));raise


if __name__=='__main__':main('--audit' in sys.argv,'--preflight' in sys.argv)
