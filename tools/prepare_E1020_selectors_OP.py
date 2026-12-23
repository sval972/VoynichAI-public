from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
(R/'results/E1020/v1/qualification').mkdir(parents=True,exist_ok=False);bindings={}
for old,new in [('tools/E999_selector_A.py','tools/E1020_selector_A.py'),('tools/E999_selector_B.py','tools/E1020_selector_B.py'),('tools/qualify_E999_selectors_v2_OP.py','tools/qualify_E1020_selectors.py')]:
 s=(R/old).read_text().replace('E999','E1020').replace('ufal.mff.cuni.cz','tc11.cvc.uab.es').replace(r'ufal\.mff\.cuni\.cz',r'tc11\.cvc\.uab\.es').replace('muscima','crohme').replace('MUSCIMA','CROHME').replace('E1020_source_spec.json','E1020_input_spec.json').replace('tools/qualify_E1020_selectors_v2_OP.py',new)
 ast.parse(s);(R/new).open('x',encoding='utf8',newline='\n').write(s);bindings[old]=sha(old);bindings[new]=sha(new)
write('data/metadata/E1020_selector_preparation.json',dict(utc=now(),namespace_only_scanner_adaptation=True,original_sources_unchanged=True,no_external_call=True,bindings=bindings));print('E1020 scoped literal scanners/fresh owned qualifier prepared; no source call.')
