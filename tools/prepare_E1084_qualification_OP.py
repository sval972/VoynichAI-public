from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
p=R/'tools/E1084_driver.py';t=p.read_text().replace('JSON_CONTRACT_REFUSAL','STATIC_INDEX_CONTRACT_REFUSAL');p.write_text(t,encoding='utf8',newline='\n')
p=R/'tools/E1084_lifecycle.py';t=p.read_text();at=t.index('def freeze():');t=t[:at]+'''def parent():
 p='data/metadata/E1083_process_outcome.json';seal=io.read('results/E1083/report_artifact_manifest.json');assert io.sha(p)==seal['hashes'][p]and io.read(p)['primary']is False
 c=io.read('data/metadata/E1084_prior_result_field_clarification.json');assert c['prior_E1083_primary_value']is False and c['prior_E1083_result_preserved']is True

'''+t[at:];t=t.replace('io.verify();','io.verify();parent();').replace('    assert validate()','    assert validate();parent()');p.write_text(t,encoding='utf8',newline='\n')
t=(R/'tools/qualify_E1079_context.py').read_text().replace('E1079','E1084');(R/'tools/qualify_E1084_context.py').open('x',encoding='utf8',newline='\n').write(t)
t=(R/'tools/qualify_E1069_response_cleanup.py').read_text().replace('E1069','E1084').replace('image/jpeg','text/html');(R/'tools/qualify_E1084_response_cleanup.py').open('x',encoding='utf8',newline='\n').write(t)
for p in(R/'tools').glob('*E1084*.py'):ast.parse(p.read_text())
print('E1084 exact parent/result consistency and UTF8 HTML context/cleanup qualifiers prepared before source; zero GETs.')
