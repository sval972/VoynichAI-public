from pathlib import Path
import sys,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
s=read('data/metadata/E1080_input_spec.json');cases=[]
assert not(R/'data/metadata/E1080_execution_spec_v2.json').exists()
assert not(R/'data/metadata/E1080_label_escape_correction.json').exists()
for target in s['target_folios']:
    p=target['full_label_pattern'];n=target['number'];side=target['side']
    good='f.'+chr(9)+'00'+n+chr(9)+side
    wrong='f.'+chr(92)+'t00'+n+chr(92)+'t'+side
    wrong_t='f.t00'+n+'t'+side
    assert [ord(x)for x in p].count(92)==2
    assert chr(92)+chr(92)not in p
    assert re.fullmatch(p,good,re.I|re.ASCII)is not None
    assert re.fullmatch(p,wrong,re.I|re.ASCII)is None
    assert re.fullmatch(p,wrong_t,re.I|re.ASCII)is None
    cases.append(dict(role=target['role'],pattern_codepoints=list(map(ord,p)),actual_tab_accepted=True,literal_backslash_t_refused=True,bare_t_refused=True))
g=read('logs/storage_resume_2026_10_03/OP_E1080_label_escape_correction_v1_guard.json');assert g['worker_returncode']==1
write('data/metadata/E1080_original_pattern_confirmation.json',dict(utc=now(),status='PASS_ORIGINAL_PATTERNS_UNCHANGED',failed_diagnosis_preserved=True,no_selector_or_source_parse=True,cases=cases,bindings={p:sha(p)for p in ['data/metadata/E1080_input_spec.json','data/metadata/E1080_preregistration.json','experiments/E1080_LABEL_ESCAPE_CORRECTION.md','experiments/E1080_LABEL_ESCAPE_CHECK_DISPOSITION.md','tools/correct_E1080_label_escape_OP.py','tools/confirm_E1080_original_patterns_OP.py','logs/storage_resume_2026_10_03/OP_E1080_label_escape_correction_v1.log','logs/storage_resume_2026_10_03/OP_E1080_label_escape_correction_v1_guard.json']}))
print('E1080 both original grammars confirmed with code-point/tab/backslash/bare-t controls; failed proposed diagnosis superseded, no source parse.')
