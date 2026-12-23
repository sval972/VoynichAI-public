from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
def put(p,t):
    ast.parse(t);(R/p).open('x',encoding='utf8',newline='\n').write(t)
for stem in ['transport','context','acquisition_check','preflight']:
    t=(R/('tools/E1084_'+stem+'.py')).read_text().replace('E1084','E1095')
    if stem=='transport':
        old='(?:"(utf-8)"|(utf-8))';new='(?:"([A-Za-z0-9._-]{1,64})"|([A-Za-z0-9._-]{1,64}))';assert old in t;t=t.replace(old,new)
    if stem=='acquisition_check':
        old="params[0][1].lower()in ['utf-8']";new="type(params[0][1]) is str and re.fullmatch('[A-Za-z0-9._-]{1,64}',params[0][1],re.ASCII)";assert old in t;t=t.replace(old,new)
    if stem=='preflight':
        old="for p,h in m['bindings'].items():assert io.sha(p)==h,p\n    assert io.runtime()==m['runtime_files']";new="assert io.verify(MANIFEST)\n    assert io.runtime()==m['runtime_files']";assert old in t;t=t.replace(old,new)
        t=t.replace('from tools.E1074_partial_preservation import check','from tools.E1092_partial_preservation import check')
    put('tools/E1095_'+stem+'.py',t)
for role in ['A','B']:
    t=(R/('tools/E1084_projection_'+role+'.py')).read_text().replace('E1084','E1095')
    t=t.replace('collected_HTML_decoded_text','collected_byte_projection_with_HTML_charrefs').replace('document_opened','linked_document_opened')
    t=t.replace('UNIQUE_LITERAL_PDF_HREF_ONLY','UNIQUE_LITERAL_DOCUMENTATION_HREF_ONLY').replace('NO_KNOWN_ENTRY_IN_SUPPORTED_INDEX','NO_FIXED_LABEL_IN_SUPPORTED_BYTE_VIEW').replace('INDEX_ONLY_NOT_RULES_DOCUMENT','DOCUMENTATION_NAVIGATION_METADATA_ONLY')
    t=t.replace('._~:/[]@!$&()*+,;=%-','._~:/@!$&()*+,;=%-')
    if role=='A':
        old="text=raw.decode('utf8','strict');assert all(not 0xD800<=ord(c)<=0xDFFF for c in text)";new="assert b'\\0' not in raw;assert s['byte_projection']=='LATIN1_BYTE_VIEW_FOR_ASCII_HTML_GRAMMAR_ONLY';text=raw.decode('latin1');assert text.encode('latin1')==raw";assert old in t;t=t.replace(old,new)
        a=t.index('    u=urllib.parse.urlsplit(href)');b=t.index('\ndef inspect',a)
        t=t[:a]+'''    u=urllib.parse.urlsplit(href);assert not u.query and not u.fragment
    if href.startswith(('https://','http://')):
        assert u.netloc in ['nlpr.ia.ac.cn','www.nlpr.ia.ac.cn'] and u.scheme in ['http','https'] and u.username is None and u.password is None and u.port is None and u.path not in ['', '/']
        return 'ABSOLUTE_HTTPS_LITERAL' if u.scheme=='https' else 'ABSOLUTE_HTTP_LITERAL'
    assert not href.startswith('//') and not u.scheme and not u.netloc and ':' not in href
    return 'ROOT_RELATIVE_LITERAL' if href.startswith('/') else 'PATH_RELATIVE_LITERAL'
''' + t[b:]
    else:
        old="source=raw.decode('utf-8')";new="if b'\\0' in raw:raise ValueError('NUL byte profile')\n    if s['byte_projection']!='LATIN1_BYTE_VIEW_FOR_ASCII_HTML_GRAMMAR_ONLY':raise ValueError('Projection profile')\n    source=''.join(chr(n) for n in raw)\n    if bytes(ord(c) for c in source)!=raw:raise ValueError('Byte roundtrip')";assert old in t;t=t.replace(old,new)
        a=t.index("    if value.startswith('https://'):");b=t.index('\ndef inspect',a)
        t=t[:a]+'''    if value.startswith(('https://','http://')):
        prefix=8 if value.startswith('https://') else 7
        authority,sep,path=value[prefix:].partition('/')
        if authority not in ('nlpr.ia.ac.cn','www.nlpr.ia.ac.cn') or not sep or not path:raise ValueError('Absolute host/nonroot path')
        return 'ABSOLUTE_HTTPS_LITERAL' if prefix==8 else 'ABSOLUTE_HTTP_LITERAL'
    if value.startswith('//') or ':' in value:raise ValueError('Relative profile')
    return 'ROOT_RELATIVE_LITERAL' if value.startswith('/') else 'PATH_RELATIVE_LITERAL'
''' + t[b:]
    # Both complete ledgers explicitly identify the reversible byte projection.
    t=t.replace("'HTML_rendering_performed':False}","'HTML_rendering_performed':False,'byte_projection':'LATIN1_BYTE_VIEW_FOR_ASCII_HTML_GRAMMAR_ONLY','non_ASCII_document_text':'UNASSESSED'}") if role=='B' else t.replace('HTML_rendering_performed=False)','HTML_rendering_performed=False,byte_projection=\'LATIN1_BYTE_VIEW_FOR_ASCII_HTML_GRAMMAR_ONLY\',non_ASCII_document_text=\'UNASSESSED\')')
    put('tools/E1095_projection_'+role+'.py',t)
print('E1095 new header/retention/context/two complete byte-view collectors prepared; old code unchanged, zero GETs.')
