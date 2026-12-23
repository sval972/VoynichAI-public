from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1];p=R/'tools/E883_fixtures.py';s=p.read_text(encoding='utf8')
s=s.replace(' from tools.E883_observe import DEFAULT',' from tools.E880_observe import DEFAULT')
s=s.replace(' reg.update(DEFAULT)\n return dict',' reg.update(DEFAULT)\n from tools.E883_synthetic import make_spec\n spec=make_spec();reg.update({k:v for k,v in spec.items() if k.startswith(("platform_source","expected_","caller_","original_function","adapter_","api_spec"))})\n return dict',1)
a=s.index(' import os\n from tools.E883_policy');b=s.index(" variant=inputs['variant']",a)
s=s[:a]+" from tools.E883_synthetic import exercise\n value.update(execution_start_utc=execution_start,process_observations=[],process_observation_overflow_count=0,denied_audit_attempts=[],adapter=exercise(reg))\n"+s[b:]
ast.parse(s);p.write_bytes(s.encode('utf8'));print('E883 owned synthetic receipts configured')
