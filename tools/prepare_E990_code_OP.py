from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E990_preregistration.json')['bindings'].items():assert sha(p)==h,p
names=['E986_io.py','E986_driver.py','E986_worker.py','E986_actual_driver_entry.py','final_E986.py','qualify_E986_outer.py','build_E986_OP.py','issue_E986_launch_permit.py','prepare_E986_reading.py','record_E986_reading.py','prepare_E986_owned_presentation_OP.py','prepare_E986_stage_manifest_OP.py']
for name in names:
 s=(R/'tools'/name).read_text(encoding='utf8').replace('E986','E990')
 if name=='E986_io.py':
  needle=" old=read('data/metadata/E983_process_partial.json');assert all(not local(path).exists()for path in old['original_missing_paths'])"
  assert needle in s;s=s.replace(needle,needle+"\n old=read('data/metadata/E988_process_partial.json');assert all(not local(path).exists()for path in old['original_missing_paths'])")
 if name=='E986_driver.py':s=s.replace('],stem,20)','],stem,180)')
 if name=='E986_worker.py':
  s=s.replace('from tools.E990_tree_A','from tools.E990_ref_A').replace('from tools.E990_tree_B','from tools.E990_ref_B').replace('import sys,os,zipfile,zlib','import sys,os,zipfile,zlib,xml.parsers.expat')
  s=s.replace('except(ValueError,TypeError,','except(SyntaxError,xml.parsers.expat.ExpatError,ValueError,TypeError,').replace('CACHED_TREE_OR_ANCHOR_CONTRACT_REFUSAL','CACHED_XML_REFERENCE_CONTRACT_REFUSAL').replace('E990 cached Git-tree actor ended; no blob/commit/source-code body followed.','E990 cached XML reference actor ended; metadata only, no source text or target follow.')
 if name=='final_E986.py':s=s.replace('limit=60','limit=60 if synthetic else 450').replace('no body text decoded or displayed','only reference metadata emitted, no source text displayed')
 if name=='issue_E986_launch_permit.py':s=s.replace("['run','independent_audit.json','raw']","['run','independent_audit.json','reading']").replace('actual local byte-integrity evaluation','actual cached XML metadata intake')
 if name=='prepare_E986_reading.py':s=s.replace('only_target_candidate_metadata=True','only_one_ref_target_and_ancestry_metadata=True').replace('no_other_paths_or_blob_commit_code_body=True','no_source_ref_or_word_body_text=True')
 if name=='record_E986_reading.py':s=s.replace('no_payload_or_unshown_candidate_read=True','no_source_body_text_or_target_follow=True')
 ast.parse(s);(R/'tools'/name.replace('E986','E990')).open('xb').write(s.encode())
write('data/metadata/E990_code_preparation.json',dict(utc=now(),templates={('tools/'+n):sha('tools/'+n)for n in names},shared_mechanical_offline_prologue_pin_gate=True,independent_full_XML_tree_and_entity_expansion_and_URI_selection=True,A_existing_parser_transiently_buffers_complete_source_text_without_extraction=True,B_machine_decodes_complete_existing_XML_without_text_emission=True,no_human_ref_or_word_text_or_target_follow=True,no_actual_XML_parse_yet=True))
print('E990 metadata-only source pipeline prepared; complete XML parsing exposure disclosed, no ref/body text emission or source request.')
