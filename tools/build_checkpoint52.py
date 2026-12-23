from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/checkpoint_resume_51.py').read_text().replace('E832','E833').replace('checkpoint_50','checkpoint_51').replace('checkpoint_51.json\';archive','checkpoint_52.json\';archive').replace('checkpoint51_20261018','checkpoint52_20261019').replace('resume_20261018_checkpoint_52','resume_20261019_checkpoint_52')
s=s.replace("assert prior['closed_scopes']==120","assert prior['closed_scopes']==121").replace("assert prior['active_owned_experiments'][0]['scope']=='E833'","assert prior['active_owned_experiments']==[]").replace('assert len(older)==120','assert len(older)==121')
s=s.replace("('PASS_SCOPED_PROVENANCE','INSTRUCTIONS_PARTIAL_OR_UNKNOWN','FIXED_WINDOW_READING_ONLY',583)","('PASS_SCOPED_PROVENANCE','FOUR_INSTRUCTION_RECORDS_LOCATED','PARTIAL',575)")
s=s.replace("assert read('results/E833/v1/observations/instruction_decision.json')['instruction_fields']['REFERENCE_RULE'] is None","assert read('results/E832/v1/observations/instruction_decision.json')['instruction_fields']['REFERENCE_RULE'] is None\nassert read('results/E833/v1/observations/73_observation.json')['view_status']=='TRUNCATED'\nassert read('results/E833/v1/observations/stop.json')['last_PDF_page']==73")
s=s.replace("['visual_events']==88","['visual_events']==93")
start=s.index("s=old.decode();");end=s.index("x=dict(",start)
s=s[:start]+'''s=old.decode();start=s.index('## Prior completed — E831');end=s.index('## Recent evidence',start);s=s[:start]+s[end:]
s+='\\n19Oct: Checkpoint52 freshly verifies E833 closed stopped reading/575auditbindings/\\n284runtime and121older manifest links without global historical body replay.\\n122closed/11actualP0partials, no active child/pendingintent. GoalACTIVEtarget29%,\\nlatest82%remaining/18%used. Next source-bound recoverability audit, no newviews.\\n';state.write_bytes(s.encode())
''' +s[end:]
s=s.replace('closed_scopes=121','closed_scopes=122').replace('latest_remaining_percent=83','latest_remaining_percent=82')
(R/'tools/checkpoint_resume_52.py').open('xb').write(s.encode())
