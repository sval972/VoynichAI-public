from pathlib import Path
from collections import Counter,defaultdict
from itertools import combinations,product
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.research_checkpoint_helpers import check_guard
o=Path('results/E265/v1');reg=load('data/metadata/E265_preregistration.json');begin=time.perf_counter();check_guard('E265_historical_alias_readiness_v1')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (o/'validation.json').exists();q=subprocess.run([sys.executable,'-m','unittest','tests.test_historical_alias_readiness'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 24 tests' in q.stderr
def overlaps(a,b):
    out=[]
    if a==b:out.append(dict(kind='IDENTICAL_IMAGE',left=a,right=b,overlap=a))
    if a!=b:
        for left,right in ((a,b),(b,a)):
            if any(right[i:i+len(left)]==left for i in range(max(0,len(right)-len(left)+1))):out.append(dict(kind='CONTAINED_IMAGE',left=left,right=right,overlap=left))
    for left,right in ((a,a),(a,b),(b,a),(b,b)):
        for count in range(1,min(len(left),len(right))):
            suffix=''.join(left[len(left)-count:]);prefix=''.join(right[:count])
            if suffix==prefix:out.append(dict(kind='PROPER_SUFFIX_PREFIX',left=left,right=right,overlap=suffix))
    return out
from src.statistics.historical_alias_readiness import overlap_witnesses
images=[''.join(x) for n in range(1,5) for x in product('ab',repeat=n)];overlap_cases=0
for a in images:
    for b in images:assert overlaps(a,b)==overlap_witnesses(a,b);overlap_cases+=1
assert overlap_cases==900
rows=readgz('data/processed/E013/v1/aligned_records.jsonl.gz');accepted=[r for r in rows if r['status']=='accepted'];raw_chars=Counter(''.join(r['facs'] for r in accepted));canonical_chars=Counter(''.join(r['dipl'] for r in accepted));pairs_counter=Counter();carriers=defaultdict(set);pages=defaultdict(set);records=defaultdict(set);whole=Counter();span_count=0
for r in accepted:
    assert len(r['outside_chunks'])==len(r['spans'])+1
    raw=r['outside_chunks'][0];target=r['outside_chunks'][0]
    for i,s in enumerate(r['spans']):
        a=s['facs']['text'];b=s['dipl']['text'];assert a and b;raw+=a+r['outside_chunks'][i+1];target+=b+r['outside_chunks'][i+1];pairs_counter[a,b]+=1;carriers[a].add(r['facs']);records[a].add(r['record_id']);whole[a]+=len(r['spans'])==1 and r['facs']==a
        if r['page_event_path'] is not None:pages[a].add(r['page_event_path'])
        span_count+=1
    assert raw==r['facs'] and target==r['dipl']
expansions=defaultdict(dict)
for (a,b),count in pairs_counter.items():expansions[a][b]=count
single={s for s in expansions if len(s)==1};families=[]
for sign in sorted(expansions):
    values=dict(sorted(expansions[sign].items()));target=next(iter(values)) if len(values)==1 else None;total=sum(values.values());failed=[]
    if len(sign)>1:failed.append('MULTI_CODEPOINT_SIGN')
    if len(values)>1:failed.append('MULTIPLE_EXPANSIONS')
    if target is not None and len(target)<2:failed.append('NOT_SHORTENING')
    if target is not None and set(target)&single:failed.append('MARKER_IN_EXPANSION')
    if len(sign)==1 and canonical_chars[sign]>0:failed.append('ALIAS_PRESENT_IN_EXPANDED_SOURCE')
    if len(sign)==1 and raw_chars[sign]-total!=0:failed.append('UNMARKED_OR_COMPOSITE_SURFACE_OCCURRENCES')
    if total<100:failed.append('FEWER_THAN_100_SPANS')
    if len(pages[sign])<3:failed.append('FEWER_THAN_3_PAGE_EVENTS')
    if len(carriers[sign])<10:failed.append('FEWER_THAN_10_CARRIER_WORD_TYPES')
    families.append(dict(sign=sign,codepoints=[f'U+{ord(c):04X}' for c in sign],expansions=values,single_expansion=target,span_occurrences=total,carrier_word_types=len(carriers[sign]),page_events=len(pages[sign]),record_ids=sorted(records[sign]),page_event_paths=sorted(pages[sign]),whole_word_occurrences=whole[sign],raw_alias_character_occurrences=raw_chars[sign] if len(sign)==1 else None,expanded_alias_character_occurrences=canonical_chars[sign] if len(sign)==1 else None,failed_conditions=failed,eligible=not failed))
assert families==load(o/'families.json');eligible=[f for f in families if f['eligible']];pair_rows=[]
for a,b in combinations(eligible,2):
    overlap=overlaps(a['single_expansion'],b['single_expansion']);pair_rows.append(dict(signs=[a['sign'],b['sign']],expansions=[a['single_expansion'],b['single_expansion']],combined_span_occurrences=a['span_occurrences']+b['span_occurrences'],overlap_witnesses=overlap,eligible=not overlap))
assert pair_rows==load(o/'pairs.json');qualifying=sorted((p for p in pair_rows if p['eligible']),key=lambda p:(-p['combined_span_occurrences'],p['signs']));chosen=qualifying[0] if qualifying else None;mapping=dict(zip(chosen['signs'],chosen['expansions'])) if chosen else {};decisions=[];selected=[]
for r in rows:
    if r['status']!='accepted':reason='ORIGINAL_E013_EXCLUSION'
    elif chosen is None:reason='NO_QUALIFYING_PAIR'
    elif not all(s['facs']['text'] in mapping for s in r['spans']):reason='OTHER_MARKED_FAMILY'
    elif ''.join(mapping[c] if c in mapping else c for c in r['facs'])!=r['dipl']:reason='GLOBAL_EXPANSION_MISMATCH'
    else:reason=None;selected.append(r)
    decisions.append(dict(record_id=r['record_id'],source_path=r['source_path'],byte_start=r['byte_start'],byte_end=r['byte_end'],page_event_path=r['page_event_path'],original_status=r['status'],excluded_reason=reason,eligible=reason is None))
    if time.perf_counter()-begin>600:dump(o/'audit_incomplete.json',dict(gates_not_scored=True));sys.exit(2)
assert decisions==readgz(o/'record_decisions.jsonl.gz') and selected==readgz(o/'eligible_original_records.jsonl.gz');support=dict(eligible_records=len(selected),changed_records=sum(len(r['spans'])>0 for r in selected),page_events=len({r['page_event_path'] for r in selected if r['page_event_path'] is not None}));ready=chosen is not None and support['eligible_records']>=1000 and support['changed_records']>=200 and support['page_events']>=5
pred=dict(at_least_two_eligible_families=len(eligible)>=2,at_least_one_overlap_safe_pair=len(qualifying)>0,chosen_pair_predictive_support_ready=ready)
expected=dict(chosen_pair=chosen,support=support,predictions=pred,joint_readiness_pass=all(pred.values()),original_records=len(rows),accepted_records=len(accepted),marked_spans=span_count,unique_signs=len(expansions),unique_sign_expansion_pairs=len(pairs_counter),ambiguous_signs=sum(len(v)>1 for v in expansions.values()),no_model_fit_or_historical_reading_adoption=True,eligible_families=len(eligible),qualifying_pairs=len(qualifying));assert expected==load(o/'summary.json') and (len(rows),len(accepted),span_count,len(expansions),len(pairs_counter))==(63226,59158,21615,31,210)
prior=prior_checks();dump(o/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=24,independent_overlap_image_pairs=overlap_cases,source_records=len(rows),accepted_pair_reconstructions=len(accepted),marked_spans=span_count,family_policy_decisions=len(families),all_marker_distributions_support_failures_pair_choices_and_original_records_exact=True,no_model_fit_or_native_exposure=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(o/'validation.json'))
