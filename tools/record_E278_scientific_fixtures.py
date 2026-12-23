from pathlib import Path
import sys,subprocess,json
root=Path.cwd();p=root/'logs/E278_scientific_fixtures.json';assert not p.exists()
command=[sys.executable,'-m','unittest','tests.test_E278_unpaired_scope','tests.test_latent_abbreviation_channel']
r=subprocess.run(command,capture_output=True,text=True);p.write_text(json.dumps(dict(command=command,returncode=r.returncode,stdout=r.stdout,stderr=r.stderr),indent=2)+'\n',encoding='utf-8');assert r.returncode==0 and 'Ran 27 tests' in r.stderr
print(dict(status='pass',tests=27))
