from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.research_checkpoint_helpers import check_guard
o=Path('results/E262/v2');reg=load('data/metadata/E262_preregistration_v2.json');begin=time.perf_counter();check_guard('E262_TRAIN_abbreviation_rivals_v2')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (o/'validation.json').exists()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_abbreviation_rival_inventory'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 24 tests' in q.stderr,(q.stdout,q.stderr)
motifs=('f','p','te','ke');maps={'A':{'f':'te','p':'ke'},'B':{'f':'ke','p':'te'}}
def literal(word,index):
    spans=[(a,a+3) for a in range(max(0,len(word)-2)) if word[a:a+3] in ('cth','ckh','cfh','cph')];out=[]
    for a in range(len(word)):
        for m in motifs:
            if word[a:a+len(m)]!=m:continue
            b=a+len(m);left='<BOS>' if a==0 else word[a-1];right='<EOS>' if b==len(word) else word[b]
            out.append(dict(motif=m,start=a,end=b,left=left,right=right,joint=left+'|'+right,benched=any(a<y and b>x for x,y in spans),stratum=('FIRST' if index==0 else 'OTHER')+'/'+('START' if a==0 else 'INNER')))
    return out
from src.statistics.abbreviation_rival_inventory import occurrences
cases=0
for size in range(5):
    for seq in product('chfpktea',repeat=size):
        word=''.join(seq)
        for index in (0,1):assert occurrences(word,index)==literal(word,index);cases+=1
assert cases==9362
def independent_stats(rows):
    p={m:{c:Counter() for c in ('left','right','joint')} for m in motifs}
    for r in rows:
        if r['benched']:continue
        p[r['motif']]['left'][r['left']]+=1;p[r['motif']]['right'][r['right']]+=1;p[r['motif']]['joint'][r['left']+'|'+r['right']]+=1
    return {m:{c:dict(sorted(v.items())) for c,v in d.items()} for m,d in p.items()}
def distance(a,b):
    n=sum(a.values());m=sum(b.values())
    if n*m==0:return None
    return F(sum(abs(a.get(k,0)*m-b.get(k,0)*n) for k in set(a)|set(b)),2*n*m)
def measure(p,mapping,c):
    values=[distance(p[a][c],p[b][c]) for a,b in mapping.items()]
    return None if None in values else sum(values,F())/2
def encoded(v):return None if v is None else [v.numerator,v.denominator]
def independent_summary(tokenrows,types,cps,coverage):
    token=independent_stats(tokenrows);typep=independent_stats(types);strata={s:independent_stats([r for r in tokenrows if r['stratum']==s]) for s in ('FIRST/START','FIRST/INNER','OTHER/START','OTHER/INNER')};common=[s for s in strata if all(sum(strata[s][m]['right'].values())>0 for m in motifs)]
    scores={label:{name:{c:encoded(measure(p,mapping,c)) for c in ('left','right','joint')} for name,mapping in maps.items()} for label,p in (('token',token),('type',typep))}
    matched={name:{c:encoded(sum((measure(strata[s],mapping,c) for s in common),F())/len(common)) if common else None for c in ('left','right','joint')} for name,mapping in maps.items()}
    counts={m:sum(token[m]['right'].values()) for m in motifs};hits={}
    for name in maps:
        hits[name]={}
        for d in ('expand','compress'):
            z=[r for r in cps if (r['assignment'],r['direction'])==(name,d)];hits[name][d]=dict(opportunities=len(z),hits=sum(bool(r['hit']) for r in z))
    forbidden={m:{'outside_published_set':sum(n for c,n in token[m]['right'].items() if c not in ('o','y','a','c','s')),'e':token[m]['right'].get('e',0),'d':token[m]['right'].get('d',0),'gallows':sum(token[m]['right'].get(c,0) for c in 'fpkt'),'<EOS>':token[m]['right'].get('<EOS>',0)} for m in ('f','p')}
    def lower(a,b):return a is not None and b is not None and F(*a)<F(*b)
    pred=dict(A_pooled_token_right_TV_lower=lower(scores['token']['A']['right'],scores['token']['B']['right']),A_role_matched_right_TV_lower_with_support=len(common)>=2 and min(counts.values())>=10 and lower(matched['A']['right'],matched['B']['right']),A_expanded_counterpart_hits_greater=hits['A']['expand']['hits']>hits['B']['expand']['hits'])
    return dict(token_profiles=token,type_profiles=typep,stratum_profiles=strata,common_support_strata=common,motif_counts=counts,scores=scores,role_matched_scores=matched,counterpart_counts=hits,follower_exceptions=forbidden,predictions=pred,coverage=coverage)
lines=readgz('results/E253/v1/line_concordance.jsonl.gz');saved=readgz(o/'reference_records.jsonl.gz');split=load('data/metadata/folio_split.json');ptr=0;views={};occ_count=cp_count=0
for view,side in (('ZL_strict-v1','left_references'),('IT_strict-v1','right_references')):
    refs=[];vocab=Counter();groups=Counter()
    for j,line in enumerate(lines):
        assert split[line['folio_group']]['split']=='train'
        for k,ref in enumerate(line[side]):
            word=ref['input_row']['token'];reason='DOCUMENTARY_GROUP' if line['folio_group'] in reg['documentary_excluded_groups'] else 'NON_LOWERCASE_TOKEN' if not word or not all('a'<=c<='z' for c in word) else None
            item=dict(view=view,E253_line_index=j,reference_index=k,original_reference=ref,excluded_reason=reason,occurrences=[] if reason else literal(word,ref['input_row']['token_index']))
            if reason is None:vocab[word]+=1;groups[line['folio_group']]+=1
            refs.append(item)
    tokenrows=[];cps=[]
    for item in refs:
        if item['excluded_reason'] is None:
            word=item['original_reference']['input_row']['token'];tokenrows.extend(item['occurrences']);out=[]
            for row in item['occurrences']:
                if row['benched']:continue
                for name,mapping in maps.items():
                    d='expand' if row['motif'] in ('f','p') else 'compress';replacement=mapping[row['motif']] if d=='expand' else next(k for k,v in mapping.items() if v==row['motif']);target=''.join((word[:row['start']],replacement,word[row['end']:]))
                    out.append(dict(assignment=name,direction=d,motif=row['motif'],start=row['start'],end=row['end'],replacement=replacement,target=target,target_frequency=vocab.get(target,0),hit=target in vocab))
            item['counterparts']=out;cps.extend(out)
        assert item==saved[ptr],dict(reference_index=ptr);ptr+=1
        if time.perf_counter()-begin>600:dump(o/'audit_incomplete.json',dict(references=ptr,gates_not_scored=True));sys.exit(2)
    types=[r for word in sorted(vocab) for r in literal(word,0)]
    coverage=dict(original_references=len(refs),selected_references=sum(r['excluded_reason'] is None for r in refs),unique_selected_words=len(vocab),groups=dict(sorted(groups.items())),excluded_reasons=dict(Counter(r['excluded_reason'] for r in refs if r['excluded_reason'])),benched_occurrences=sum(r['benched'] for r in tokenrows))
    views[view]=independent_summary(tokenrows,types,cps,coverage);occ_count+=len(tokenrows);cp_count+=len(cps)
assert all(r['excluded_reason']=='DOCUMENTARY_GROUP' for r in saved if r['original_reference']['input_row']['folio_group']=='f85_f86')
assert ptr==len(saved)==19933 and views==load(o/'witness_summaries.json')
pred={k:all(s['predictions'][k] for s in views.values()) for k in next(iter(views.values()))['predictions']};expected=dict(predictions=pred,joint_descriptive_pass=all(pred.values()),views=2,original_reference_rows=ptr,TRAIN_only=True,witnesses_not_independent=True,no_representation_or_sound_or_translation_adoption=True);assert expected==load(o/'summary.json')
prior=prior_checks();dump(o/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=24,exhaustive_word_role_cases=cases,original_references=ptr,independent_occurrence_records=occ_count,independent_counterpart_records=cp_count,all_profiles_integer_TV_roles_exclusions_and_predictions_exact=True,TRAIN_only=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(o/'validation.json'))
