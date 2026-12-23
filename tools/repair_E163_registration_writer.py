from pathlib import Path
import json
root=Path.cwd().resolve();p=root/'results/E163/v1';dest=root/'results/E163/registration_attempt_001'
assert p.is_relative_to(root) and dest.is_relative_to(root) and not dest.exists()
p.rename(dest)
(dest/'failure.json').write_text(json.dumps(dict(stage='registration writer before model scoring',error='dump expected Path, received str',no_registration_created=True,no_model_scoring=True,subsequent_run_refused_missing_registration=True),indent=2)+'\n',encoding='utf-8')
f=root/'tools/register_E163_posterior_length.py';s=f.read_text(encoding='utf-8-sig').replace("dump('data/metadata/E163_preregistration.json',", "dump(Path('data/metadata/E163_preregistration.json'),").replace("dump('data/metadata/E163_exposure.json',", "dump(Path('data/metadata/E163_exposure.json'),")
f.write_text(s,encoding='utf-8')
