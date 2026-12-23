from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name in ['driver','worker','io']:
    origin='E1069'if name=='io'else'E1068';text=(R/('tools/'+origin+'_'+name+'.py')).read_text().replace(origin,'E1070')
    if name=='io':
        a=text.index('def public(a):');b=text.index('def exact_return',a)
        text=text[:a]+'''def public(a):
 return dict(P0=a['P0'],status=a['status'],primary=a['primary'],complete_ledgers_identical=a['complete_ledgers_identical'],metadata=None if a['projection']is None else a['projection']['summary'],physical_observers=1,independent_paleographic_verification=False)
def render(a):
 payload=json.dumps(public(a),ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii');assert len(payload)<=read(SPEC)['summary_payload_cap']
 raw=b'E1070 ONE OBSERVER / FIXED TWO-ROW OVERVIEW READABILITY ONLY.\\n'+payload+b'\\nNo independently verified physical reading, encoder, native meaning or decipherment.\\n';assert len(raw)<=read(SPEC)['view_cap'];return raw

'''+text[b:]
    with(R/('tools/E1070_'+name+'.py')).open('x',encoding='utf8',newline='\n')as f:f.write(text)
print('E1070 observation process/delivery/runtime scaffold created; no source pixels viewed.')
