from pathlib import Path
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import serialize
from tools.E242_supplied_length_helpers import graphs
from tools.E212_context_helpers_v2 import exact_distance
O=Path('results/E244/v1');reg=load('data/metadata/E244_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'units').exists();(O/'units').mkdir();G={(m,r):g for(m,r,n),g in graphs().items() if n};rows=[];begin=time.perf_counter()
for i,c in enumerate(load('results/E243/v1/cases.json')):
    m=c['message'];assert len(m['truth'])==120 and sha(c['original_source_file'])==c['original_source_sha256'];local=[]
    for arm,model in (('MATCHING_TRIGRAM',m['language']),('OTHER_LANGUAGE_TRIGRAM','EN' if m['language']=='LA' else 'LA')):
        g=G[model,c['rate']];edges,n=g.edges(c['tokens']);T=g.stream_mass(edges,n,m['truth']);unrestricted=None
        for mode in ('UNRESTRICTED','SUPPLIED_LENGTH'):
            result=g.parse(c['tokens']) if mode=='UNRESTRICTED' else g.parse_length(c['tokens'],120);pred=result['selected_plaintext'];S=result['selected_stream_weight'];errors=exact_distance(m['truth'],pred or '');r=dict(case_index=i,case_id=c['case_id'],message_id=m['message_id'],language=m['language'],group=m['group'],kind=m['kind'],rate=c['rate'],arm=arm,candidate_model=model,mode=mode,supplied_length=120 if mode=='SUPPLIED_LENGTH' else None,result=serialize(result),known_truth_weight=serialize(T),known_truth_retained=T>0,decoded_length=len(pred or ''),edit_errors=errors,exact=pred==m['truth'],truth_vs_selected_stream_mass='truth_above' if T>S else 'selected_above' if S>T else 'tie')
            if mode=='UNRESTRICTED':unrestricted=r
            r.update(unrestricted_edit_errors=unrestricted['edit_errors'],unrestricted_exact=unrestricted['exact'],paired_improvement=errors<unrestricted['edit_errors'],paired_regression=errors>unrestricted['edit_errors']);rows.append(r);local.append(r)
    dump(O/'units'/f'{i:02d}.json',local);dump(O/'progress.json',dict(cases=i+1,outputs=len(rows),seconds=time.perf_counter()-begin));print(load(O/'progress.json'),flush=True)
    if time.perf_counter()-begin>900:dump(O/'incomplete.json',dict(cases=i+1,gates_not_scored=True));sys.exit(2)
groups=[]
for lang in ('LA','EN'):
    for kind in ('natural','shuffled'):
        for rate in ('0','0.03'):
            for arm in ('MATCHING_TRIGRAM','OTHER_LANGUAGE_TRIGRAM'):
                for mode in ('UNRESTRICTED','SUPPLIED_LENGTH'):
                    rr=[r for r in rows if(r['language'],r['kind'],r['rate'],r['arm'],r['mode'])==(lang,kind,rate,arm,mode)];assert len(rr)==4 and len({r['group'] for r in rr})==4;groups.append(dict(language=lang,kind=kind,rate=rate,arm=arm,mode=mode,messages=4,distinct_groups=4,characters=480,edit_errors=sum(r['edit_errors'] for r in rr),CER=sum(r['edit_errors'] for r in rr)/480,exact_messages=sum(r['exact'] for r in rr),decoded_characters=sum(r['decoded_length'] for r in rr),unrestricted_edit_errors=sum(r['unrestricted_edit_errors'] for r in rr),unrestricted_exact_messages=sum(r['unrestricted_exact'] for r in rr),improved_messages=sum(r['paired_improvement'] for r in rr),regressed_messages=sum(r['paired_regression'] for r in rr)))
unrest=[g for g in groups if(g['kind'],g['rate'],g['arm'],g['mode'])==('natural','0.03','MATCHING_TRIGRAM','UNRESTRICTED')];fixed=[g for g in groups if(g['kind'],g['rate'],g['arm'],g['mode'])==('natural','0.03','MATCHING_TRIGRAM','SUPPLIED_LENGTH')]
gates=dict(all_zero_exact=all(r['exact'] for r in rows if r['rate']=='0'),all_literal_truth_supported=all(r['known_truth_retained'] for r in rows),all_supplied_lengths_respected=all(r['decoded_length']==120 for r in rows if r['mode']=='SUPPLIED_LENGTH'),unrestricted_matching_natural_one_percent_each=all(g['edit_errors']*100<=480 for g in unrest),all_eight_supplied_length_matching_natural_exact=sum(g['exact_messages'] for g in fixed)==8,supplied_length_matching_errors_no_worse_each=all(g['edit_errors']<=g['unrestricted_edit_errors'] for g in fixed),supplied_length_matching_exact_count_no_worse_each=all(g['exact_messages']>=g['unrestricted_exact_messages'] for g in fixed))
dump(O/'strata.json',groups);dump(O/'summary.json',dict(gates=gates,joint_broader_known_key_gate=all(gates.values()),cases=32,outputs=128,natural_messages=8,shuffled_messages=8,distinct_groups_each=4,sourceworks_each=1,adaptive_previously_exposed_development=True,known_key=True,supplied_length_only_labelled_arm=True,no_hidden_key_or_language_identity_or_native_claim=True,seconds=time.perf_counter()-begin));print(load(O/'summary.json'))
