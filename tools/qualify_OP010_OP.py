from pathlib import Path
import sys,json,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import OP010_io as io
from tools.OP010_status_A import project as A,PHRASES as PA
from tools.OP010_status_B import project as B,PHRASES as PB
assert PA=={k:list(v)for k,v in PB};cases=0
def test(value,status='COMPLETE',flags=None):
 global cases
 raw=json.dumps(value,ensure_ascii=False).encode('utf8');a=A(raw);assert a==B(raw)and a['status']==status
 if flags is not None:assert a['flags']==flags
 cases+=1;return a
for c,phrases in PA.items():
 for j,p in enumerate(phrases):
  expected={k:k==c for k in PA}
  for v in [p,p.upper(),'('+p+')',p+'\r\n'+p]:
   a=test(v,flags=expected);assert all(m['phrase_id']==j for m in a['matches'])
  for v in ['x'+p,p+'x','_'+p,p+'_','1'+p,p+'1']:test(v,flags={k:False for k in PA})
test('',flags={k:False for k in PA});test('unrelated',flags={k:False for k in PA})
a=test('search failed; no search results; search is unavailable',flags={k:True for k in PA});assert len(a['matches'])==3
test('x'*256);test('x'*257,'REFUSED_STRING_CAP');test('é','REFUSED_NOT_ASCII');test('𐐀','REFUSED_NOT_ASCII')
for x in [None,0,False,{},[],{'content':[]}]:test(x,'REFUSED_TYPE')
for raw in [b'"\xff"',b'"\\ud800"',b'{"x":1,"x":2}',b'NaN',b'{',b'\xef\xbb\xbf"search failed"']:
 assert A(raw)==B(raw)and A(raw)['status']=='REFUSED_STRICT_UTF8_JSON';cases+=1
exact=b'"x"'+b' '*(512-3);assert A(exact)==B(exact)and A(exact)['status']=='COMPLETE';assert A(exact+b' ')==B(exact+b' ')and A(exact+b' ')['status']=='REFUSED_RAW_CAP';cases+=2
for p in(R/'tools').glob('*OP010*.py'):ast.parse(p.read_text(encoding='utf8'))
paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*OP010*')if p.is_file()]+[io.REG,'experiments/OP010_RETURN_STATUS_HINT_PROTOCOL.md','tools/E1000_frame_A.py','tools/E1000_frame_B.py']
io.write('data/metadata/OP010_qualification.json',dict(utc=io.now(),status='PASS',owned_cases=cases,bindings={p:io.sha(p)for p in paths},actual_status_parses=0,network_calls=0))
print('OP010 fixed phrase/strict frame/whole refusal owned qualification PASS; real returns not interpreted.')
