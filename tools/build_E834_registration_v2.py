from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/prepare_E834_registration.py').read_text().replace("['E824','E826','E831','E832','E833']","['E824','E831','E832','E833']")
s=s.replace("protocol='experiments/", "inputs.append('results/E826/v1/observations/form_decision.json')\ninputs += ['experiments/E834_REGISTRATION_PATH_ADDENDUM_v2.md','tools/prepare_E834_registration.py','logs/storage_resume_2026_10_03/E834_registration_v1.log','logs/storage_resume_2026_10_03/E834_registration_v1_guard.json']\nprotocol='experiments/")
s=s.replace("protocol,'tools/prepare_E834_registration.py'","protocol,'tools/prepare_E834_registration_v2.py','tools/build_E834_registration_v2.py'")
(R/'tools/prepare_E834_registration_v2.py').open('xb').write(s.encode())
