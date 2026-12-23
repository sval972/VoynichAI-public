from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/probe_E1056_owned_engines_OP.py').read_text(encoding='utf8').replace('E1056_directory_B import','E1056_directory_B_v2 import').replace('E1056_owned_PDFs import','E1056_owned_PDFs_v2 import').replace("qualification/prep'","qualification/prep_v2'").replace('E1056_owned_engine_probe.json','E1056_owned_engine_probe_v2.json')
(R/'tools/probe_E1056_owned_engines_v2_OP.py').open('x',encoding='utf8',newline='\n').write(s)
s=(R/'tools/probe_E1056_owned_wrapper_OP.py').read_text(encoding='utf8').replace("io.local(io.BASE).mkdir(parents=True,exist_ok=False)\n",'').replace('probe_E1056_owned_engines_OP.py','probe_E1056_owned_engines_v2_OP.py').replace("owned_probe_controller'","owned_probe_controller_v2'")
(R/'tools/probe_E1056_owned_wrapper_v2_OP.py').open('x',encoding='utf8',newline='\n').write(s)
print('E1056 owned corrected-instrument probe prepared; original probe retained.')
