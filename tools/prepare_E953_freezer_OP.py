from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
s=(R/'tools/freeze_E950.py').read_text('utf8').replace('E950','E953').replace("'tools/register_E953.py'","'tools/register_E953_v2.py'").replace("'OP_E953_registration_v1'","'OP_E953_registration_v2'")
s=s.replace("'OP_E953_qualification_build_v1',",'').replace("'OP_E953_freezer_preparation_v1']","'OP_E953_outer_qualification_v1','OP_E953_freezer_preparation_v1']")
needle="assert not io.local(io.BASE+'/raw').exists()and not io.local(io.BASE+'/tool_intent.json').exists()"
assert needle in s
s=s.replace(needle,needle+"\nz=io.read(io.BASE+'/outer_qualification.json');assert z['status']=='PASS'and len(z['fresh_full_outer_entries'])==4 and len(z['failed_or_missing_or_deadline_and_no_replacement_controls'])==5 and z['same_exact_outer_script']and z['preexisting_config_never_overwritten']and z['all_owned_children_ended']\nio.write(io.BASE+'/final_config.json',dict(version='E953_IMMUTABLE_OUTER_V1',source=io.BASE+'/raw/0.json',out=io.BASE+'/run',dest=io.BASE+'/independent_audit.json'))")
s=s.replace("paths=set(r['bindings'])", "paths={io.BASE+'/final_config.json'}|set(r['bindings'])")
s=s.replace("for p in paths:\n if p.endswith('.py')", "for tag in ['OP_E953_registration_v1']:\n paths.update('logs/storage_resume_2026_10_03/'+tag+suffix for suffix in ['.log','_guard.json'])\nfor p in paths:\n if p.endswith('.py')")
ast.parse(s);(R/'tools/freeze_E953.py').open('x',encoding='utf8').write(s)
print('E953 freezer requires exact outer qualification and creates immutable actual config once before freeze.')
