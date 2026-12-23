from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
stage=sys.argv[1];assert stage in ('known','pruning')
verify_bindings(load('data/metadata/E745_'+stage+'_output_freeze.json')['bindings']);check_guard('E745_'+stage.upper()+'_CONTROL')
truth=load('results/E745/v1/reference_truth.json');keys=readgz('results/E745/v1/known/accepted_keys.jsonl.gz');key=truth['reference_visible_key']
if stage=='known':
    s=load('results/E745/v1/known/summary.json')
    assert s['status']=='EXACT' and s['exact_key_count']==1 and s['exact_analysis_count']==truth['E734_known_map_expected_count']
    assert len(keys)==1 and keys[0]['mapping']==key and keys[0]['witness']['output']==truth['plaintext_unit_stream']
    detail=dict(expected_labelled_count=truth['E734_known_map_expected_count'])
else:
    p=readgz('results/E745/v1/pruning/propagation.jsonl.gz')[0]
    assert p['status']!='NO_KEY' and all(v in p['domains'][j] for j,v in enumerate(key))
    for step in p['steps']:
        for name in ('domains','domains_in','domains_out'):
            if name in step:assert all(v in step[name][j] for j,v in enumerate(key))
    g=p['last_complete_graph'];checked=0
    if g is not None:
        assert g['complete'];records=readgz('results/E745/v1/pruning/compiler_records.jsonl.gz');ids={(r['incoming_prefix'],r['word'],r['rule_id']):i for i,r in enumerate(records)};states={tuple(st):i for i,st in enumerate(g['states'])};pos=0;prefix=''
        w=keys[0]['witness']
        for word,rid,piece in zip(w['words'],w['rule_ids'],w['emissions']):
            idx=ids[prefix,word,rid];assert records[idx]['emission']==piece
            assert idx in {e['record'] for e in g['edges'][states[pos,prefix]]}
            pos+=len(piece);prefix=records[idx]['outgoing_prefix'];checked+=1
        assert pos==len(truth['plaintext_unit_stream']) and not prefix
    detail=dict(reference_retained_all_certified_domains=True,complete_mask_known_witness_edges_checked=checked,censored_partial_graph_used_as_filter=False,pruning_status=p['status'],pruning_reason=p['reason'])
out=Path('results/E745/v1/'+stage+'_gate.json');assert not out.exists()
dump(out,dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',output_freeze_sha256=sha('data/metadata/E745_'+stage+'_output_freeze.json'),**detail));print(dict(stage=stage,status='PASS',**detail))
