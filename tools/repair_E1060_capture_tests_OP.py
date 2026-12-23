from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
old='tools/E1060_capture_V8_checks.js.txt';s=(R/old).read_text();assert s.count('"long"})))throw')==1
new='tools/E1060_capture_V8_checks_v2.js.txt';(R/new).open('x',encoding='utf8',newline='\n').write(s.replace('"long"})))throw','"long"}))throw'))
write('data/metadata/E1060_capture_qualification_v1_failure.json',dict(utc=now(),stage='OWNED_V8_TEST_FUNCTION_COMPILATION',status='FAIL_SYNTAX',error='Unexpected token closing parenthesis',actual_managed_calls=0,original_test_path=old,original_test_SHA256=sha(old),replacement_test_path=new,replacement_test_SHA256=sha(new),source_capture_code_unchanged=True,actual_capture_not_started=True))
print('E1060 original owned-test syntax failure preserved; separate v2 test corrects extra test-only parenthesis.')
