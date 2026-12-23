from pathlib import Path
from collections import Counter
from itertools import product,chain
from fractions import Fraction
import sys,gzip,json,random,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E711_ordered_event_oracle import score_order,histogram_moments,event_moments,convolve
from src.statistics.word_inventory_null import cantelli_reference_bound
for n in ['preregistration','code_freeze','output_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E711_'+n+'.json')['bindings'])
check_guard('E711_EXACT_WORD_PERMUTATION_CONTROLS');out=Path('results/E711/v1');receipt=load(out/'run_receipt.json');assert receipt['all_requested_cases_completed'] and receipt['moment_questions']==5035 and receipt['raw_jsonl_bytes']<=134217728
def read(name):
    with gzip.open(out/name,'rt',encoding='utf8') as f:
        for line in f:yield json.loads(line)
def fractions(r):return {k:Fraction(int(v['numerator']),int(v['denominator'])) for k,v in r.items()}
modes=[None,(0,0),(0,1),(1,0),(1,1)];histograms={};orders=0
expected=chain.from_iterable(product(range(4),repeat=n) for n in range(9))
for seq,r in zip(expected,read('all_category_orders.jsonl.gz'),strict=True):
    assert r['sequence']==list(seq);counts=tuple(sum(c==k for c in seq) for k in range(4));assert r['counts']==list(counts);scores=[score_order(seq,m) for m in modes];assert r['scores']==scores;hs=histograms.setdefault(counts,[Counter() for _ in modes])
    for h,s in zip(hs,scores,strict=True):h[s]+=1
    orders+=1
assert orders==87381 and len(histograms)==495
questions=list(read('moment_questions.jsonl.gz'));assert len(questions)==5035;qi=0;tailtests=zero_variance=0
for counts,hs in sorted(histograms.items(),key=lambda item:(sum(item[0]),item[0])):
    for mode,h in zip(modes,hs,strict=True):
        r=questions[qi];assert r['case']==qi and r['kind']=='EXHAUSTIVE' and r['counts']==list(counts) and r['endpoints']==(list(mode) if mode is not None else None);assert r['histogram']==[[t,n] for t,n in sorted(h.items())];v=fractions(r['moments']);assert v==histogram_moments(h) and v['variance']>=0;zero_variance+=v['variance']==0
        for threshold in range(sum(counts)+2):
            N=sum(h.values())
            for side in ['upper','lower']:
                actual=Fraction(sum(n for t,n in h.items() if (t>=threshold if side=='upper' else t<=threshold)),N);distance=Fraction(threshold)-v['mean'] if side=='upper' else v['mean']-Fraction(threshold);expected_bound=Fraction(1) if distance<=0 else v['variance']/(v['variance']+distance*distance);value=cantelli_reference_bound(v['mean'],v['variance'],threshold,side);assert value==expected_bound and actual<=value<=1;tailtests+=1
        qi+=1
rng=random.Random(711);started=time.monotonic()
for ci in range(512):
    seq=[rng.randrange(4) for _ in range(rng.randint(9,128))];counts=[seq.count(c) for c in range(4)]
    for mode in modes:
        r=questions[qi];assert r['case']==qi and r['kind']=='SEEDED_LONG' and r['counts']==counts and r['endpoints']==(list(mode) if mode is not None else None);v=fractions(r['moments']);assert v==event_moments(counts,mode) and v['variance']>=0;qi+=1
    if ci and ci%128==0:print(dict(long_countvectors_audited=ci,seconds=time.monotonic()-started),flush=True)
assert qi==5035;rng=random.Random(711);compound=load(out/'compound_groups.json');assert len(compound)==32
for ci,r in enumerate(compound):
    expected=[];hists=[]
    for j in range(rng.randint(1,5)):
        seq=[rng.randrange(4) for _ in range(rng.randint(0,6))];counts=[seq.count(c) for c in range(4)];mi=rng.randrange(5);mode=modes[mi];expected.append(dict(counts=counts,endpoints=list(mode) if mode is not None else None));hists.append(histograms[tuple(counts)][mi])
    assert r['case']==ci and r['blocks']==expected;assert fractions(r['moments'])==histogram_moments(convolve(hists))
audit=dict(all_complete=True,fixtures=receipt['fixtures'],exhaustive_countvectors=495,exhaustive_orders=orders,exhaustive_moment_questions=2475,seeded_countvectors=512,seeded_moment_questions=2560,total_moment_questions=5035,compound_groups=32,exact_tail_bound_checks=tailtests,exhaustive_zero_variance_questions=zero_variance,all_rational_comparisons_exact=True,no_native_or_paper_data=True,no_meaning_or_language_claim=True)
dump(out/'independent_audit.json',audit);print(audit)
