"""One-time source-code scaffold, no scientific input/source access."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name in ['driver','worker','io']:
    text=(R/('tools/E1063_'+name+'.py')).read_text().replace('E1063','E1067').replace('262144',"s['private_result_cap']")
    if name=='io':
        text=text.replace("('data/raw/external_methods/E1067','*')","('data/raw/external_manuscripts/E1067','*')")
        a=text.index('def public(a):');b=text.index('def exact_return',a)
        text=text[:a]+'''def public(a):
 p=a['projection']
 return dict(P0=a['P0'],status=a['status'],primary=a['primary'],complete_ledgers_identical=a['complete_ledgers_identical'],metadata=None if p is None else p['summary'],image_body_service_pointers_unselected=True)
def render(a):
 payload=json.dumps(public(a),ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii');assert len(payload)<=read(SPEC)['summary_payload_cap']
 raw=b'E1067 EXACT RESOURCE / COMPLETE MANIFEST METADATA ONLY.\\n'+payload+b'\\nNo image, physical reading, historical truth or Voynich meaning established.\\n';assert len(raw)<=read(SPEC)['view_cap'];return raw

'''+text[b:]
    if name=='worker':
        text=text.replace("ledger=dest[:-5]+'_ledger.json';", "assert len(__import__('json').dumps(dict(status=status,projection=projection),ensure_ascii=True).encode('ascii'))<=s['private_result_cap'];ledger=dest[:-5]+'_ledger.json';")
    with(R/('tools/E1067_'+name+'.py')).open('x',encoding='utf8',newline='\n')as f:f.write(text)
print('E1067 independent-process scaffold created; no source access.')
