from pathlib import Path
import sys,json,itertools,copy,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import OP011_io as io
from tools.OP011_select_A import extract as A
from tools.OP011_select_B import extract as B
m=dict(path='results/OWNED/report_artifact_manifest.json',SHA256='a'*64);h='b'*64;cases=0
def test(v,claims,issues):
 global cases
 raw=json.dumps(v,ensure_ascii=False).encode('utf8');a=A(raw,m);assert a==B(raw,m)and len(a['claims'])==claims and len(a['issues'])==issues;cases+=1;return a
test({},0,0);test([],0,1);test(dict(hashes={}),0,0);test(dict(hashes=[]),0,1)
for field in ['hashes','frozen_input_hash_checks']:
 for path in ['data/raw/a','data/raw/é/quoted $` name.bin','data/raw/a.b/c_d+e']:
  a=test({field:{path:h}},1,0);assert a['claims'][0]['path']==path
 for path in ['data/raw/../a','data/raw//a','data/raw/./a','data/raw/a\\b','data/raw/a:b','data/raw/a\0b','data/raw/NUL','data/raw/com1.txt','data/raw/a'+'x'*1024]:test({field:{path:h}},0,1)
 for bad in [None,1,False,{},[],h.upper(),'0'*63,'0'*65,'z'*64]:test({field:{'data/raw/a':bad}},0,1)
test(dict(hashes={'other/a':h,'DATA/raw/a':h}),0,0)
a=test(dict(hashes={'data/raw/a':h},frozen_input_hash_checks={'data/raw/a':'c'*64}),2,0);assert a['claims'][0]['field']!=a['claims'][1]['field']and a['claims'][0]['expected_SHA256']!=a['claims'][1]['expected_SHA256']
for raw in [b'{"hashes":{},"hashes":{}}',b'NaN',b'"\xff"',b'"\\ud800"',b'{}extra']:
 a=A(raw,m);assert a==B(raw,m)and a['claims']==[]and a['issues'][0]['reason']=='STRICT_JSON_REFUSAL';cases+=1
# A/B ordering must retain every field claim, including repeated raw hashes.
paths=['data/raw/'+str(i)for i in range(6)]
for order in itertools.permutations(paths):
 a=test(dict(hashes={p:h for p in order}),6,0);assert [r['path']for r in a['claims']]==sorted(paths)
for p in(R/'tools').glob('*OP011*.py'):ast.parse(p.read_text(encoding='utf8'))
pins=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*OP011*')if p.is_file()]+['tools/E1000_frame_A.py','tools/E1000_frame_B.py','experiments/OP011_STAGE_PRESENTATION_ADDENDUM.md',io.REG]
io.write('data/metadata/OP011_selector_qualification.json',dict(utc=io.now(),status='PASS',owned_cases=cases,bindings={p:io.sha(p)for p in pins},actual_manifest_parses=0,raw_source_hashes_started=0));print('OP011 owned claim/path/schema/order selectors PASS; no source manifest parsed or raw source hashed.')
