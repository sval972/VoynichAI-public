"""Metadata-only invariant for the consumed E1053 view; never print its output."""
def validate(p,original,returned,raw,intent,missing_exists,hashes_match):
 assert p['P0']=='PARTIAL_ORIGINAL_AGGREGATE_DELIVERY_TRUNCATED'
 assert p['is_original_P0_partial'] is True and p['additional_original_P0_partial'] is True
 assert p['prediction_pass'] is None and p['network_calls']==p['source_prose_human_views']==0
 assert p['actual_metadata_actors_started']==2 and p['all_owned_children_ended'] is True
 assert p['normal_reading_return_and_closure_not_backfilled'] is True
 assert p['original_intent_consumed_TRUNCATED'] is True and p['no_replay_or_result_mining'] is True
 assert original['P0']=='PASS_SCOPED_PROVENANCE' and original['all_owned_children_ended'] is True
 assert returned['exit_code']==0 and returned.get('session_id') is None
 assert returned['output'].encode('ascii')==raw and len(raw)==intent['bytes']==719
 assert type(missing_exists)is list and missing_exists and all(x is False for x in missing_exists)
 assert hashes_match is True
 return True

def check():
 from tools import E1053_io as io
 p=io.read('data/metadata/E1053_process_partial.json');root=io.BASE+'/reading'
 original=io.read(p['original_metadata_final']);returned=io.read(root+'/original_tool_return.json');raw=io.local(root+'/common_ascii.txt').read_bytes();intent=io.read(root+'/intent.json')
 hashes_match=io.sha(p['original_metadata_final'])==p['original_metadata_final_SHA256'] and io.sha(root+'/original_tool_return.json')==p['retained_original_tool_return_SHA256'] and io.sha(root+'/common_ascii.txt')==intent['SHA256']
 return validate(p,original,returned,raw,intent,[io.local(x).exists()for x in p['original_missing_paths']],hashes_match)
