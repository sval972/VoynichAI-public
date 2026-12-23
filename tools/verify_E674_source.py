from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E674_independent_events import expected_alignment
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze','source_freeze']:verify_bindings(load('data/metadata/E674_'+n+'.json')['bindings'])
check_guard('E674_AUTHENTIC_EVENT_ALIGNMENT');out=Path('results/E674/v1/SOURCE');s=load(out/'summary.json');assert s['status']=='COMPLETE';docs=[next(iter(read('results/E673/v1/SOURCE/'+n+'_index.jsonl.gz')))['index'] for n in ['cipher_transcription','german_deciphered']];expected=expected_alignment(*docs);actual,=read(out/'source_alignment.jsonl.gz');assert actual==expected
assert s['events']==len(expected['event_comparisons']) and s['exact_full_signature_agreement']==expected['exact_full_signature_agreement'] and s['candidate_pairing_ready']==expected['candidate_pairing_ready'] and s['status_counts']==dict(collections.Counter(r['status'] for r in expected['event_comparisons'])) and s['candidate_pair_roles']==dict(collections.Counter(r['pair_role'] for r in expected['candidate_pairs']))
for name,doc in zip(['cipher_sidecar','answer_sidecar'],docs,strict=True):
    side=expected[name];assert s['extension_header_line_indices'][name]==[r['v1_line_index'] for r in side['lines'] if r['header_grammar_extension_applied']]
    for old,new in zip(doc['lines'],side['lines'],strict=True):
        if old['line_kind'] in ['BODY','CATCHWORD','BLANK']:assert new['new_line_kind']==old['line_kind'] and not new['header_grammar_extension_applied']
        if new['header_grammar_extension_applied']:assert old['line_kind']=='COMMENT' and new['new_line_kind']=='PAGE_HEADER'
    assert len(side['lines'])==len(doc['lines'])
assert s['headers_each']==[len(expected[n]['headers']) for n in ['cipher_sidecar','answer_sidecar']]
dump(out/'independent_audit.json',dict(all_complete=True,events=s['events'],exact_full_signature_agreement=s['exact_full_signature_agreement'],candidate_pairing_ready=s['candidate_pairing_ready'],candidate_pair_roles=s['candidate_pair_roles'],P1='PASS',P2='PASS',P3='PASS',no_alignment_producer_import=True,old_source_and_field_bytes_unchanged=True,format_correspondence_not_semantic_truth=True));print(dict(events=s['events'],pairs=s['candidate_pair_roles'],ready=s['candidate_pairing_ready']))
