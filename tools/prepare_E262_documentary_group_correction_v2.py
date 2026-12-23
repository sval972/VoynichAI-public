from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
source_prefix='tools/';pairs=[]
for kind in ('run','verify'):
    source=Path(source_prefix+kind+'_E262_TRAIN_abbreviation_rivals.py');target=Path(source_prefix+kind+'_E262_TRAIN_abbreviation_rivals_v2.py');assert not target.exists()
    text=source.read_text(encoding='utf-8');assert text.count("Path('results/E262/v1')")==1 and text.count("load('data/metadata/E262_preregistration.json')")==1
    text=text.replace("Path('results/E262/v1')","Path('results/E262/v2')").replace("load('data/metadata/E262_preregistration.json')","load('data/metadata/E262_preregistration_v2.json')")
    if kind=='verify':
        assert text.count("check_guard('E262_TRAIN_abbreviation_rivals_v1')")==1;text=text.replace("check_guard('E262_TRAIN_abbreviation_rivals_v1')","check_guard('E262_TRAIN_abbreviation_rivals_v2')")
        text=text.replace("assert ptr==len(saved)==19933", "assert all(r['excluded_reason']=='DOCUMENTARY_GROUP' for r in saved if r['original_reference']['input_row']['folio_group']=='f85_f86')\nassert ptr==len(saved)==19933")
    target.write_text(text,encoding='utf-8');pairs.append(dict(source=source.as_posix(),source_sha256=sha(source),target=target.as_posix(),target_sha256=sha(target),only_output_registration_guard_and_compound_exclusion_audit_changed=True))
p=Path('data/metadata/E262_v2_wrapper_provenance.json');assert not p.exists();dump(p,dict(clones=pairs,original_v1_outputs_preserved=True,reason='f85/f86 illustrative folios belong to f85_f86 compound archive group'))
print(dict(status='prepared',clones=2))
