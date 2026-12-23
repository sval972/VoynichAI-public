from pathlib import Path
from datetime import datetime,timezone
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E785_locator import encode_page
from tools.E785_reference import reference_encoding
from tools.run_E785 import write
spec=[({'literal':''},0,'EMPTY',b''),({'literal':'abc'},3,'COMPLETE',b'abc'),({'literal':'abc'},2,'BYTE_CAP_STOP',b'ab'),({'literal':'€'},1,'BYTE_CAP_STOP',b'\xe2'),({'literal':'€'},3,'COMPLETE','€'.encode()),({'literal':'a\ud800b'},64,'ENCODING_ERROR_STOP',b'a'),({'literal':'ab\ud800'},1,'ENCODING_ERROR_STOP',b'a'),({'repeat':'a','count':262144},33554432,'COMPLETE',b'a'*262144),({'repeat':'a','count':262145},33554432,'BYTE_CAP_STOP',b'a'*262144),({'literal':'x'},0,'BYTE_CAP_STOP',b'')]
rows=[]
for expression,remaining,status,body in spec:
    text=expression['literal'] if 'literal' in expression else expression['repeat']*expression['count']
    p=encode_page(text,remaining);r=reference_encoding(text,remaining);assert p==r and p['status']==status and p['body']==body
    value={k:v for k,v in p.items() if k!='body'};value['body_hex']=p['body'].hex()
    rows.append(dict(expression=expression,remaining=remaining,expected_status=status,expected_body_sha256=__import__('hashlib').sha256(body).hexdigest(),result=value))
for remaining in [True,-1,33554433,'3']:
    for fn in [encode_page,reference_encoding]:
        try:fn('x',remaining)
        except ValueError:pass
        else:raise AssertionError('remaining bound')
write('results/E785/v1/caps_qualification.json',dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',source_free=True,no_historical_text_extraction=True,fixtures=rows,invalid_remaining_cases=4,UTF8_boundary_partial_not_complete=True))
print('PASS:10UTF8/cap/encoding fixtures,4invalidremaining controls; no historical source')
