"""Prospectively registered E1091 proof before unchanged original E1089 phases."""
import re,os,runpy
from tools import E1089_io as old
from tools import E1091_io as graph
from tools.E1091_lifecycle import completed
from tools.E1091_final_contract import render as graph_render
from tools.E1085_io import exact_return
BASE='results/E1089_companion/v1';DEFINITION='data/metadata/E1089_companion_definition_v1.json';FREEZE='data/metadata/E1089_companion_code_freeze_v1.json'
PHASES={'font_gate':'font_gate','raster':'raster','image_prepare':'prepare_images','delivery':'delivery','pair_prepare':'prepare_pair','view_record':'record_view','final':'final','prepare':'prepare','record':'record','closure':None}
TAGS={'font_gate':'OP_E1089_font_gate_v1','raster':'OP_E1089_raster_v1','image_prepare':'OP_E1089_image_prepare_v1','delivery':'OP_E1089_delivery_v1','pair_prepare':'OP_E1089_pair_prepare_v1','view_record':'OP_E1089_view_return_v1','final':'OP_E1089_final_v1','prepare':'OP_E1089_reading_prepare_v1','record':'OP_E1089_reading_return_v1','closure':'OP_E1089_closure_v1'}
def eligible(old_spec,new_spec,a,outcome,receipt):
    assert all(type(v)is dict for v in [old_spec,new_spec,a,outcome,receipt])
    for spec in [old_spec,new_spec]:assert type(spec['source'])is str and spec['source']and type(spec['source_bytes'])is type(spec['expected_page_count'])is type(spec['physical_PDF_page'])is int and spec['source_bytes']>0 and spec['expected_page_count']>=2 and spec['physical_PDF_page']==2 and type(spec['source_SHA256'])is str and re.fullmatch('[0-9a-f]{64}',spec['source_SHA256'])
    assert all(type(old_spec[k])is type(new_spec[k])and old_spec[k]==new_spec[k]for k in ['source','source_bytes','source_SHA256','expected_page_count','physical_PDF_page'])
    assert type(new_spec['unique_font_cap'])is int and 0<new_spec['unique_font_cap']<=128
    assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['primary']is True and a['complete_contracts_identical']is True and a['all_owned_children_ended']is a['source_identity_after']is True and a['status']=='TWO_COMPLETE_SUPPORTED_GRAPH_CONTRACTS_AGREE'
    p=a['projection'];assert type(p)is dict and p['graph_profile_supported']is p['all_declared_fonts_supported']is True and type(p['page_count'])is type(p['physical_PDF_page'])is int and p['page_count']==new_spec['expected_page_count']and p['physical_PDF_page']==2 and type(p['font_records'])is list and len(p['font_records'])<=new_spec['unique_font_cap'];ids=[]
    for row in p['font_records']:assert type(row)is dict and set(row)=={'xref','classification'}and type(row['xref'])is int and row['xref']>0 and type(row['classification'])is str and row['classification']in graph.CLASSES-{'UNSUPPORTED_FONT_PROFILE'};ids.append(row['xref'])
    assert ids==sorted(set(ids))and outcome['P0']==a['P0']and outcome['status']==a['status']and outcome['primary']is True and outcome['is_original_P0_partial']is False and outcome['all_owned_children_ended']is True
    assert receipt['status']=='COMPLETE'and receipt['whole_original_saved_before_display']is receipt['exact_whole_bytes_received']is True and type(receipt['original_SHA256'])is str and re.fullmatch('[0-9a-f]{64}',receipt['original_SHA256']);return True
def gated(old_spec,new_spec,a,outcome,receipt,callback):
    assert eligible(old_spec,new_spec,a,outcome,receipt)and callable(callback);return callback()
def actual(qualified=True):
    assert type(qualified)is bool and old.verify()and graph.verify();definition=old.read(DEFINITION);assert old.verify_map(definition['bindings'])
    if qualified:assert old.verify_map(old.read(FREEZE)['bindings']);old.guard('OP_E1089_companion_freeze_v1')
    a=completed();outcome=old.read('data/metadata/E1091_process_outcome.json');root=graph.BASE+'/reading';receipt=old.read(root+'/return.json');m=old.read('results/E1091/report_artifact_manifest.json');assert m['status']=='pass'and old.verify_map(m['hashes'])and old.verify_map(m['frozen_input_hash_checks'])
    for path in [graph.FREEZE,graph.BASE+'/independent_audit.json',root+'/return.json',root+'/original_tool_return.json','data/metadata/E1091_process_outcome.json']:assert m['hashes'][path]==old.sha(path)
    for tag,script in [('OP_E1091_reading_return_v1','tools/run_E1091_record_OP.py'),('OP_E1091_closure_v1','tools/close_E1091_OP.py')]:assert old.guard(tag)['script']==script
    original=root+'/original_tool_return.json';raw=old.local(root+'/common_ascii.txt').read_bytes();intent=old.read(root+'/intent.json');assert raw==graph_render(a,old.read(graph.SPEC))and old.sha(root+'/common_ascii.txt')==intent['SHA256']and len(raw)==intent['bytes']and receipt['original_SHA256']==old.sha(original)and exact_return(old.read(original),raw)
    assert eligible(old.read(old.SPEC),old.read(graph.SPEC),a,outcome,receipt)
    return dict(status='COMPLETE_QUALIFIED_E1091_COMPANION_PROOF',source_SHA256=old.read(old.SPEC)['source_SHA256'],physical_PDF_page=2,E1091_manifest_SHA256=old.sha('results/E1091/report_artifact_manifest.json'),E1091_audit_SHA256=old.sha(graph.BASE+'/independent_audit.json'),E1091_receipt_SHA256=old.sha(root+'/return.json'),E1091_freeze_SHA256=old.sha(graph.FREEZE),original_E1089_freeze_SHA256=old.sha(old.FREEZE),companion_definition_SHA256=old.sha(DEFINITION),source_graph_APIs_rerun=0,source_or_image_callbacks_invoked=0)
def stage(phase):
    assert phase in PHASES;proof=actual();intent=BASE+'/'+phase+'_intent.json';old.write(intent,dict(utc=old.now(),creator_pid=os.getpid(),phase=phase,proof=proof,check_before_dependent_callback=True));
    if phase=='closure':runpy.run_path(str(old.R/'tools/close_E1089_v3_OP.py'),run_name='__main__')
    else:
        from tools import E1089_lifecycle as life
        getattr(life,PHASES[phase])()
    old.write(BASE+'/'+phase+'_return.json',dict(utc=old.now(),creator_pid=os.getpid(),phase=phase,status='CALL_RETURNED',intent_SHA256=old.sha(intent),proof_rechecked_before_callback=True))
def verify_phase(phase):
    g=old.guard(TAGS[phase]);expected='tools/run_E1089_companion_'+phase+'_OP.py';assert g['script']==expected;intent=old.read(BASE+'/'+phase+'_intent.json');receipt=old.read(BASE+'/'+phase+'_return.json');assert type(intent['creator_pid'])is type(receipt['creator_pid'])is int and intent['creator_pid']==receipt['creator_pid']==g['worker_pid']and intent['phase']==receipt['phase']==phase and receipt['status']=='CALL_RETURNED'and intent['check_before_dependent_callback']is receipt['proof_rechecked_before_callback']is True and receipt['intent_SHA256']==old.sha(BASE+'/'+phase+'_intent.json')and g['started_utc']<=intent['utc']<=receipt['utc']<=g['finished_utc'];assert intent['proof']==actual();return True
