from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
# Replace the unexecuted copied lifecycle before any qualification/freeze.
p=R/'tools/E1042_lifecycle.py';s=p.read_text();s=s[:s.index('def close():')]
s=s.replace('reports/E1042_SOURCE_FREE_COMPONENT_ARGUMENT.md','reports/E1042_SOURCE_FREE_GROUPING_ARGUMENT.md').replace('exact TRAIN polyline group/component model only.','exact TRAIN integer grouping ambiguity model only.').replace("'tools/E1039_lifecycle.py',","'tools/E1039_lifecycle.py','tools/E1039_parser_A.py','tools/E1039_parser_B.py','data/metadata/E1039_input_spec.json',")
s=s.replace('Straight interpolation/serialized groups are not physical ink/contact, native units or decipherment.','Generated alternative is not observed history; no physical ink/contact, native units or decipherment.')
s+='''def close():
 from tools.E1042_finish import close as finish
 finish()
''';p.write_text(s,encoding='utf8',newline='\n')
for p in (R/'tools').glob('*E1042*.py'):
 if p.name==Path(__file__).name:continue
 s=p.read_text();s=s.replace('only_declared_TRAIN_polyline_model','only_declared_TRAIN_integer_grouping_model');p.write_text(s,encoding='utf8',newline='\n')
print('E1042 unexecuted template semantics replaced before qualification; active closure explicit.')
