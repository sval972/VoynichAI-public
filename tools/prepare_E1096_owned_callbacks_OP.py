from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1096_io as io
for role in ['A','B']:
    p=R/f'tools/E1096_projection_{role}.py';t=p.read_text()
    if role=='A':
        t=t.replace('def kind(href):','def kind(href,hosts):').replace("u.netloc in ['nlpr.ia.ac.cn','www.nlpr.ia.ac.cn']","u.netloc in hosts").replace('kind(rawhref_value)','kind(rawhref_value,s[\'allowed_literal_hosts\'])')
    else:
        t=t.replace('def reference(value):','def reference(value,hosts):').replace("authority not in ('nlpr.ia.ac.cn','www.nlpr.ia.ac.cn')","authority not in hosts").replace('reference(rawvalues[0])','reference(rawvalues[0],s[\'allowed_literal_hosts\'])')
    ast.parse(t);p.write_text(t,encoding='utf8',newline='\n')
root=io.BASE+'/owned';io.local(root).mkdir(parents=True,exist_ok=False)
io.local(root+'/.gitattributes').open('x',encoding='ascii').write('*.bin -text -diff -whitespace\n')
raw=b'<!doctype html><html><head><base href="https://owned.invalid/base/"></head><body><a href="other.html">Other \xff\x80</a><a class="x" href="known-format.html">OWNED Documentation</a></body></html>'
p=root+'/fixture_html.bin';io.local(p).open('xb').write(raw)
spec=dict(url='https://owned.invalid/fixture.html',Accept='text/html',Accept_Encoding='identity',User_Agent='E1096 OWNED NO NETWORK',accepted_MIME=['text/html'],body_cap=65536,socket_seconds=1,total_body_budget_seconds=2,chunk_size=512,target_anchor_text='OWNED Documentation',anchor_cap=16,base_cap=4,private_result_cap=65536,summary_payload_cap=4096,byte_projection='LATIN1_BYTE_VIEW_FOR_ASCII_HTML_GRAMMAR_ONLY',allowed_literal_hosts=['owned.invalid'])
io.write('data/metadata/E1096_callback_spec.json',spec)
base=dict(index=0,raw_start_tag='<base href="https://owned.invalid/base/">',parsed_attributes=[['href','https://owned.invalid/base/']],raw_quoted_href_lexemes=['https://owned.invalid/base/'],parsed_href_values=['https://owned.invalid/base/'])
a=dict(index=0,raw_start_tag='<a href="other.html">',parsed_attributes=[['href','other.html']],raw_quoted_href_lexemes=['other.html'],parsed_href_values=['other.html'],collected_byte_projection_with_HTML_charrefs='Other '+chr(255)+chr(128))
b=dict(index=1,raw_start_tag='<a class="x" href="known-format.html">',parsed_attributes=[['class','x'],['href','known-format.html']],raw_quoted_href_lexemes=['known-format.html'],parsed_href_values=['known-format.html'],collected_byte_projection_with_HTML_charrefs='OWNED Documentation')
selected=dict(literal_href='known-format.html',URI_reference_kind='PATH_RELATIVE_LITERAL',matching_anchor_indices=[1],first_matching_collected_byte_projection_with_HTML_charrefs='OWNED Documentation',raw_base_elements=[base],relative_reference_resolved=False,linked_document_opened=False)
summary=dict(known_target_text='OWNED Documentation',anchor_count=2,base_count=1,matching_anchor_count=1,distinct_supported_literal_hrefs=1,selected=selected,index_role='DOCUMENTATION_NAVIGATION_METADATA_ONLY',HTML_rendering_performed=False,byte_projection='LATIN1_BYTE_VIEW_FOR_ASCII_HTML_GRAMMAR_ONLY',non_ASCII_document_text='UNASSESSED')
expected=dict(status='UNIQUE_LITERAL_DOCUMENTATION_HREF_ONLY',primary=True,summary=summary,complete_anchor_ledger=[a,b],complete_base_ledger=[base],matching_anchor_indices=[1])
io.write('data/metadata/E1096_owned_fixture.json',dict(utc=io.now(),path=p,bytes=len(raw),SHA256=io.sha(p),oracle=expected,real_source_bytes=0,non_ASCII_bytes='Invented FF/80 boundary values, not a Unicode or language reading.'))
print('E1096 invented raw byte HTML and independent complete hand ledger defined before actual contexts; no source/network.')
