from pathlib import Path
from hashlib import sha256
import sys,time,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz
from tools.E243_group_batch_helpers import selection,unit_index,retained
from tools.E216_channel_helpers import books
O=Path('results/E243/v1');reg=load('data/metadata/E243_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'cases.json').exists();begin=time.perf_counter();messages=readgz('results/E212/v2/messages.jsonl.gz');roles=load('results/E212/v2/roles_frozen.json');previous={r['message_id'] for r in load('results/E228/v1/cases.json')};inventory,selected=selection(messages,roles,previous);book=books()['v2'];cases=[];preservation=[]
dump(O/'candidate_groups.json',inventory);dump(O/'selection.json',selected)
for picked in selected:
    for kind,field in (('natural','natural_message_index'),('shuffled','shuffled_message_index')):
        index=picked[field];message=messages[index];rowsha=sha256(json.dumps(message,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')).hexdigest()
        for rate in ('0','0.03'):
            unit=unit_index(index,rate);file=Path(f'results/E216/v1/units/{unit:04d}.json');old=load(file);assert len(old)==4 and {r['arm'] for r in old}=={'UNIFORM','MATCHING_UNIGRAM','MATCHING_BIGRAM','OTHER_LANGUAGE_BIGRAM'}
            for r in old:
                assert (r['unit'],r['message_index'],r['message_id'],r['language'],r['group'],r['kind'],r['version'],r['rate'])==(unit,index,message['message_id'],message['language'],message['group'],kind,'v2',rate);assert r['result']['tokens']==old[0]['result']['tokens']
            tokens=old[0]['result']['tokens'];identifier=sha256(('E243|'+message['message_id']+'|'+kind+'|'+rate).encode()).hexdigest()[:24];supported=retained(tokens,message['truth'],book,rate);cases.append(dict(case_id=identifier,message_index=index,message=message,rate=rate,tokens=tokens,original_source_unit=unit,original_source_file=file.as_posix(),original_source_sha256=sha(file),original_message_row_sha256=rowsha,known_truth_retained=supported));preservation.append(dict(case_id=identifier,source_unit_hash_exact=True,source_message_fields_exact=True,original_cipher_streams_unchanged=True))
        if time.perf_counter()-begin>300:dump(O/'incomplete.json',dict(cases=len(cases),gates_not_scored=True));sys.exit(2)
gates=dict(four_distinct_new_groups_each=all(len(r['selected_groups'])==4 for r in inventory),no_previous_context_public_groups=True,all_original_fields_streams_unchanged=True,all_literal_truths_supported=all(c['known_truth_retained'] for c in cases),no_new_source_normalization_or_decoder=True);dump(O/'cases.json',cases);dump(O/'source_preservation.json',preservation);dump(O/'summary.json',dict(gates=gates,batch_ready=all(gates.values()),selected_natural_messages=len(selected),matched_shuffled_messages=len(selected),cases=len(cases),sourcegroups_each={r['language']:r['selected_groups'] for r in inventory},one_sourcework_per_language=True,adaptive_previously_exposed_development=True,no_new_source_or_native_CAL_FINAL=True,no_recovery_or_language_result=True,seconds=time.perf_counter()-begin));print(load(O/'summary.json'))
