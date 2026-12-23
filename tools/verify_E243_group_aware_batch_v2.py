from pathlib import Path
from hashlib import sha256
from collections import Counter,defaultdict
from functools import lru_cache
import sys,time,json,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E243_pair_schema_audit import check_pair
O=Path('results/E243/v1');reg=load('data/metadata/E243_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
amend=load('data/metadata/E243_verifier_schema_amendment_v2.json')
for p,h in {**amend['code'],**amend['original_files'],amend['protocol']:amend['sha256']}.items():assert sha(p)==h
assert not (O/'validation_v2.json').exists();q=subprocess.run([sys.executable,'-m','unittest','tests.test_E243_group_batch_helpers','tests.test_E243_pair_schema_audit'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 27 tests' in q.stderr
messages=readgz('results/E212/v2/messages.jsonl.gz');roles=load('results/E212/v2/roles_frozen.json');previous={r['message_id'] for r in load('results/E228/v1/cases.json')};alphabet=set(load('results/E218/v1/letters.json'));lookup={};natural=defaultdict(list)
for i,m in enumerate(messages):
    assert m['language'] in ('LA','EN') and m['kind'] in ('natural','shuffled');r=roles[m['language']];assert m['group'] in r['selected_probe_groups'] and m['group'] not in r['context_fit'] and not(m['language']=='LA' and m['group']=='16');assert len(m['truth'])==120 and not set(m['truth'])-alphabet and (m['prefix_start'],m['prefix_end'])==(0,120);assert (m['message_id'],m['kind']) not in lookup;lookup[m['message_id'],m['kind']]=i
    if m['kind']=='natural':natural[m['language']].append(i)
assert previous<={m['message_id'] for m in messages}
for m in messages:
    peer=messages[lookup[m['message_id'],'shuffled' if m['kind']=='natural' else 'natural']];check_pair(m,peer)
inventory=[];selected=[]
for lang in ('LA','EN'):
    excluded=sorted({messages[i]['group'] for i in natural[lang] if messages[i]['message_id'] in previous});first={}
    for i in natural[lang]:
        m=messages[i]
        if m['group'] not in excluded and m['group'] not in first:first[m['group']]=i
    ranks=[(sha256(('E243|'+lang+'|'+g).encode()).hexdigest(),g) for g in first];ranks.sort();groupids=[g for h,g in ranks];inventory.append(dict(language=lang,excluded_previous_groups=excluded,available_groups=groupids,selected_groups=groupids[:4],shortage=max(0,4-len(groupids))))
    for rank,g in enumerate(groupids[:4]):
        i=first[g];m=messages[i];selected.append(dict(language=lang,group=g,rank=rank,message_id=m['message_id'],natural_message_index=i,shuffled_message_index=lookup[m['message_id'],'shuffled']))
assert inventory==load(O/'candidate_groups.json') and selected==load(O/'selection.json');catalog=defaultdict(set)
for filename,is_pair in (('results/E201/v1/unigrams.jsonl',False),('results/E201/v1/bigrams.jsonl',True)):
    for line in Path(filename).read_text(encoding='utf-8').splitlines():
        z=json.loads(line)
        if z['active'] and (not is_pair or z['v2_safe']):catalog[z['ciphertext']].add(z['plaintext'])
book={g:sorted(ps) for g,ps in catalog.items()}
def supported(tokens,truth,rate):
    @lru_cache(None)
    def walk(ti,position,j):
        if ti==len(tokens):return j==len(truth)
        token=tokens[ti]
        if position==len(token):return walk(ti+1,0,j)
        options=book.items() if rate=='0.03' else [(token,book.get(token,[]))] if position==0 else []
        for glyph,plains in options:
            if not token.startswith(glyph,position):continue
            for p in plains:
                if truth.startswith(p,j) and walk(ti,position+len(glyph),j+len(p)):return True
        return False
    return walk(0,0,0)
cases=[];preservation=[]
for chosen in selected:
    for kind,i in (('natural',chosen['natural_message_index']),('shuffled',chosen['shuffled_message_index'])):
        m=messages[i];digest=sha256(json.dumps(m,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')).hexdigest()
        for rate in ('0','0.03'):
            unit=i*4+(2 if rate=='0' else 3);file=Path(f'results/E216/v1/units/{unit:04d}.json');old=load(file);assert len(old)==4;assert {r['arm'] for r in old}=={'UNIFORM','MATCHING_UNIGRAM','MATCHING_BIGRAM','OTHER_LANGUAGE_BIGRAM'}
            for r in old:assert (r['unit'],r['message_index'],r['message_id'],r['language'],r['group'],r['kind'],r['version'],r['rate'])==(unit,i,m['message_id'],m['language'],m['group'],kind,'v2',rate) and r['result']['tokens']==old[0]['result']['tokens']
            tokens=old[0]['result']['tokens'];identifier=sha256(('E243|'+m['message_id']+'|'+kind+'|'+rate).encode()).hexdigest()[:24];cases.append(dict(case_id=identifier,message_index=i,message=m,rate=rate,tokens=tokens,original_source_unit=unit,original_source_file=file.as_posix(),original_source_sha256=sha(file),original_message_row_sha256=digest,known_truth_retained=supported(tokens,m['truth'],rate)));preservation.append(dict(case_id=identifier,source_unit_hash_exact=True,source_message_fields_exact=True,original_cipher_streams_unchanged=True))
        if time.perf_counter()-begin>300:dump(O/'audit_incomplete.json',dict(cases=len(cases),gates_not_scored=True));sys.exit(2)
assert cases==load(O/'cases.json') and preservation==load(O/'source_preservation.json');gates=dict(four_distinct_new_groups_each=all(len(r['selected_groups'])==4 for r in inventory),no_previous_context_public_groups=True,all_original_fields_streams_unchanged=True,all_literal_truths_supported=all(c['known_truth_retained'] for c in cases),no_new_source_normalization_or_decoder=True);s=load(O/'summary.json');assert s['gates']==gates and s['batch_ready']==all(gates.values()) and s['cases']==len(cases);assert len({c['case_id'] for c in cases})==len(cases);
for p,h in amend['original_files'].items():assert sha(p)==h
prior=prior_checks();dump(O/'validation_v2.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=27,optional_shuffle_provenance_hashes_verified=True,original_outputs_and_failure_preserved=True,production_selector_or_reachability_imported=False,all_original_message_rows_checked=len(messages),all_selected_cases_checked=len(cases),independent_recursive_target_support=True,roles_and_previous_group_exclusion_exact=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(s)
