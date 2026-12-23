from pathlib import Path
import sys,copy,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
s=read('data/metadata/E1080_input_spec.json');v=copy.deepcopy(s);rows=[]
for old,new in zip(s['target_folios'],v['target_folios']):
    n,side=old['number'],old['side'];tab='f.\t00'+n+'\t'+side;literal='f.\\t00'+n+'\\t'+side
    assert re.fullmatch(old['full_label_pattern'],tab,re.I|re.ASCII)is None
    assert re.fullmatch(old['full_label_pattern'],literal,re.I|re.ASCII)is not None
    new['full_label_pattern']=r'(?:f[.]?[ \t]*)?0*'+n+r'[ \t]*'+side
    assert re.fullmatch(new['full_label_pattern'],tab,re.I|re.ASCII)is not None
    assert re.fullmatch(new['full_label_pattern'],literal,re.I|re.ASCII)is None
    rows.append(dict(role=old['role'],original_pattern=old['full_label_pattern'],execution_pattern=new['full_label_pattern'],actual_tab_case=tab,literal_backslash_case=literal,original_actual_tab=False,original_literal_backslash=True,corrected_actual_tab=True,corrected_literal_backslash=False))
write('data/metadata/E1080_execution_spec_v2.json',v)
write('data/metadata/E1080_label_escape_correction.json',dict(utc=now(),before_selector_code_or_actual_source_parse=True,originals_preserved=True,cases=rows,only_changed_keys=['target_folios[0].full_label_pattern','target_folios[1].full_label_pattern'],bindings={p:sha(p)for p in ['data/metadata/E1080_input_spec.json','data/metadata/E1080_execution_spec_v2.json','data/metadata/E1080_preregistration.json','experiments/E1080_LABEL_ESCAPE_CORRECTION.md','tools/correct_E1080_label_escape_OP.py']}))
print('E1080 owned escape defect demonstrated and additive execution specification corrected before selector/source work; originals unchanged.')
