from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
q=read('results/E999/v1/selector_qualification.json');assert q['status']=='PASS'
folder=R/'results/E999/v1/prebuild/boundary_v2';folder.mkdir(parents=True,exist_ok=False)
for path in ['tools/E999_selector_A.py','tools/E999_selector_B.py']:
 p=R/path;(folder/p.name).open('xb').write(p.read_bytes());s=p.read_text()
 if path.endswith('_A.py'):
  old='(?<![A-Za-z0-9_:/@?&=.-])';new='(?<![^\\s\"\\x27()\\[\\]{}<>`,])';assert old in s;s=s.replace(old,new)
 else:
  old='if first and window[first-1]in bad_before:continue';new="if first and not(window[first-1].isspace()or window[first-1]in delimiters):continue";assert old in s;s=s.replace(old,new)
 ast.parse(s);p.write_bytes(s.encode())
s=(R/'tools/qualify_E999_selectors_OP.py').read_text().replace("write('results/E999/v1/selector_qualification.json'","write('results/E999/v1/selector_qualification_v2.json'").replace("'tools/qualify_E999_selectors_OP.py'","'tools/qualify_E999_selectors_v2_OP.py'")
needle="p=test('order dedup'";at=s.index(needle);s=s[:at]+"for prefix in ['é','𐐀','$','!','/','=',':']:\n test('non-delimiter left prefix '+repr(prefix),lambda e,prefix=prefix:e.update(return_value=prefix+base['return_value']),False)\n"+s[at:];ast.parse(s);(R/'tools/qualify_E999_selectors_v2_OP.py').open('xb').write(s.encode())
write('data/metadata/E999_boundary_v2_preparation.json',dict(utc=now(),reason='Registered literal-boundary requirement is positive delimiter membership; original inherited negative ASCII predecessor set missed Unicode/other prefixes',original_qualification_preserved_PASS_for_original_cases=True,new_owned_adversarial_cases=7,source_result_not_used=True,no_external_call_yet=True,old_algorithm_bindings=q['algorithm_bindings'],archives={p.relative_to(R).as_posix():sha(p.relative_to(R))for p in folder.iterdir()},new_bindings={p:sha(p)for p in ['tools/E999_selector_A.py','tools/E999_selector_B.py','tools/qualify_E999_selectors_v2_OP.py']}))
print('E999 prospective positive-delimiter correction prepared; original versions/test result retained, no actual source.')
