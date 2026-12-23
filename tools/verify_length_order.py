"""E093 independent conditioned permutations, rational paths/products and ranks."""
import sys,random,math,statistics,hashlib,subprocess
from pathlib import Path
from fractions import Fraction
from collections import defaultdict,Counter
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.verify_domain_transfer import state,bag
from src.models.context_path_reference import decoder
OUT=ROOT/'results/E093/v1';LANGS=['LA','EN'];ARMS=['PREFIX','BALANCED','BIBLE'];POSITIONS=['PREFIX','MIDDLE','TAIL']
def rhash(p):return hashlib.sha256((str(p.numerator)+'/'+str(p.denominator)).encode()).hexdigest()
def logscore(p,u,n):
 if not n:return None
 r=p/u;return (math.log(r.numerator)-math.log(r.denominator))/n

def verify(lang,arm,pos):
 stem=f'{lang}_{arm}_{pos}';out=OUT/stem;assert not (out/'verification.json').exists();reg=load('data/metadata/E093_preregistration.json');freeze=load(OUT/'frozen.json');assert reg['frozen_utc']<freeze['created_utc']<load(out/'started.json')['created_utc']
 for p,h in {**reg['inputs'],**freeze['hashes'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
 fit=readgz(f'results/E089/v1/fit_{lang}.jsonl.gz') if arm=='BALANCED' else readgz(f'results/E088/v1/fit_{lang}_{"NEW" if arm=="PREFIX" else arm}.jsonl.gz');st=state(fit);expected=load('results/E089/v1/models.json')[lang] if arm=='BALANCED' else load('results/E088/v1/models.json')[lang+'_'+('NEW' if arm=='PREFIX' else arm)];assert st==expected;reference=decoder(st);lex=defaultdict(list)
 for w in st['words']:lex[bag(w)].append(w)
 request=readgz(OUT/'requests'/f'{stem}.jsonl.gz');source=readgz(f'results/E090/v1/{lang}/{arm}_{pos}/segments.jsonl.gz');queries={r['token_id']:r for r in readgz(f'results/E090/v1/{lang}/query_{pos}.jsonl.gz')};assert len(request)==len(source);groupids=[g['group'] for g in load(f'results/E090/v1/{lang}/intervals.json')];unigram={g:Fraction(1) for g in groupids};counts=Counter()
 for r,s in zip(request,source):
  assert set(r)=={'segment','group','token_ids','candidates','unigram_probability','lengths'};ids=s['source_token_ids'];gs={queries[i]['group'] for i in ids};assert len(gs)==1;g=gs.pop();candidates=[sorted(lex.get(bag(queries[i]['target']),[])) or ['<UNK>'] for i in ids];u=Fraction(1)
  for cs in candidates:u*=max(Fraction(2*st['words'].get(w,0)+1,2*st['n']+st['k']) for w in cs)
  assert r==dict(segment=s['segment'],group=g,token_ids=ids,candidates=candidates,unigram_probability=[u.numerator,u.denominator],lengths=[len(queries[i]['target']) for i in ids]);assert candidates==s['candidates'];unigram[g]*=u;counts[g]+=len(ids)
 natural=[r for r in readgz(f'results/E091/v1/{stem}/paths.jsonl.gz') if r['repetition']==0]
 records=readgz(out/'paths.jsonl.gz');assert len(records)==100*len(request);group_scores=readgz(out/'group_scores.jsonl.gz');expected_scores=[];products={g:[] for g in groupids};nwords=0
 for rep in range(100):
  rng=random.Random(930000+10000*LANGS.index(lang)+1000*POSITIONS.index(pos)+rep);product={g:Fraction(1) for g in groupids};moved=Counter();changed=Counter()
  for si,r in enumerate(request):
   order=list(range(len(r['token_ids'])))
   if rep:
    for length in sorted(set(r['lengths'])):
     dest=[i for i,value in enumerate(r['lengths']) if value==length];source=dest.copy();rng.shuffle(source)
     for i,j in zip(dest,source):order[i]=j
   assert sorted(order)==list(range(len(order))) and [r['lengths'][i] for i in order]==r['lengths']
   cs=[r['candidates'][i] for i in order];dec=reference(cs);actual=records[rep*len(request)+si];assert actual==dict(repetition=rep,segment=r['segment'],order=order,bigram=dec['bigram'],best_probability=dec['best_probability'],optimal_paths=dec['optimal_paths']);nwords+=len(cs);product[r['group']]*=Fraction(*dec['best_probability']);moved[r['group']]+=sum(i!=j for i,j in enumerate(order));changed[r['group']]+=sum(r['candidates'][i]!=r['candidates'][j] for i,j in enumerate(order))
   if rep==0:assert actual==natural[si]
  for g in groupids:products[g].append(product[g]);expected_scores.append(dict(repetition=rep,group=g,n=counts[g],context_probability_sha256=rhash(product[g]),unigram_probability_sha256=rhash(unigram[g]),score=logscore(product[g],unigram[g],counts[g]),identity_moved=moved[g],candidate_values_changed=changed[g]))
 assert expected_scores==group_scores;rankrows=[]
 for g in groupids:
  pp=products[g];actual=pp[0];high=len([p for p in pp[1:] if p>actual]);same=len([p for p in pp[1:] if p==actual]);scores=[logscore(p,unigram[g],counts[g]) for p in pp];rankrows.append(dict(language=lang,arm=arm,position=pos,group=g,n=counts[g],references=99,greater=high,equal=same,less=99-high-same,rank_numerator=1+high+same,rank_denominator=100,all_tied=same==99,actual_score=scores[0],reference_min=min(scores[1:]) if counts[g] else None,reference_median=statistics.median(scores[1:]) if counts[g] else None,reference_max=max(scores[1:]) if counts[g] else None,actual_minus_reference_mean=scores[0]-statistics.mean(scores[1:]) if counts[g] else None))
 assert rankrows==load(out/'ranks.json');valid=[r for r in rankrows if r['n']];hist={label:sum(low<=r['rank_numerator']<=high for r in valid) for label,low,high in [('1',1,1),('2-5',2,5),('6-10',6,10),('11-50',11,50),('51-100',51,100)]};summary=dict(language=lang,arm=arm,position=pos,source_groups=len(groupids),nonempty_groups=len(valid),all_tied=sum(r['equal']==99 for r in valid),beats_all_99=hist['1'],rank_histogram=hist,median_actual_score=statistics.median(r['actual_score'] for r in valid) if valid else None,median_actual_minus_reference_mean=statistics.median(r['actual_minus_reference_mean'] for r in valid) if valid else None);assert summary==load(out/'summary.json');dump(out/'verification.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),exact_paths=len(records),token_predictions=nwords,group_scores=len(group_scores),ranks=len(rankrows)));print(stem,'verified',len(records),flush=True)
def final():
 assert not (OUT/'validation.json').exists();checks={};summary=[]
 for l in LANGS:
  for a in ARMS:
   for p in POSITIONS:
    stem=f'{l}_{a}_{p}';v=load(OUT/stem/'verification.json');assert v['status']=='pass' and v['verifier_sha256']==sha(__file__);checks[stem]=v;summary.append(load(OUT/stem/'summary.json'))
 tests=subprocess.run([sys.executable,'-m','unittest','tests.test_length_order','tests.test_context_score','tests.test_selected_context'],cwd=ROOT,capture_output=True,text=True,timeout=120);(OUT/'tests.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8');assert tests.returncode==0;prior=len(prior_checks());from tools.verify_length_selection import verify_family
 family=verify_family();dump(OUT/'model_summary.json',summary);dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),prior_unique_hashes=prior,tests=18,family=family,family_verifier_sha256=sha('tools/verify_length_selection.py'),checks=checks,exact_paths=sum(v['exact_paths'] for v in checks.values()),token_predictions=sum(v['token_predictions'] for v in checks.values()),group_scores=sum(v['group_scores'] for v in checks.values()),rank_rows=sum(v['ranks'] for v in checks.values()),main_holdout_used=False));print('PASS prior',prior,flush=True)
if __name__=='__main__':final() if sys.argv[1]=='final' else verify(*sys.argv[1:4])
