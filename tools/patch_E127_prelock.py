from pathlib import Path
import json
p=Path('tools/prepare_prospective_models.py');s=p.read_text(encoding='utf-8-sig');s=s.replace('models=models,evaluation_executable=',"models=models,verification_reference_hashes={'data/processed/loci.jsonl':sha('data/processed/loci.jsonl')},evaluation_executable=");p.write_text(s,encoding='utf-8')
Path('logs/E127_prelock_command_error.json').write_text(json.dumps(dict(phase='Before native fitting or validation access',error='PowerShell quoting parser error in combined file-write/patch command; no command executed',resolution='Separate here-string file write and Python patch; scientific protocol unchanged'),indent=2)+'\n',encoding='utf-8')

