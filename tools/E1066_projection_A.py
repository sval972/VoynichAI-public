"""Whole rendered field via regex/URI components; output only original slices."""
import re,urllib.parse,hashlib
def inspect(raw,s):
 assert type(raw)is bytes and 0<len(raw)<=s['body_cap'];text=raw.decode('utf8');assert text.encode('utf8')==raw
 m=re.fullmatch(r'L([0-9]+): Digitised Content:\nL([0-9]+):     【([0-9]+)†([!-~]{1,1024})⧉†([A-Za-z0-9.-]{1,255})】',text);assert m
 first,second,link=(int(m[k])for k in [1,2,3]);assert second==first+1 and link>0;viewer=m[4];host=m[5];u=urllib.parse.urlsplit(viewer);assert viewer.startswith('https://')and u.scheme=='https'and u.netloc=='iiif.bl.uk'and host==u.netloc and u.path=='/uv/'and u.query==''and u.fragment.startswith('?manifest=')and u.username is None and u.password is None and u.port is None
 parameter=u.fragment[len('?manifest='):];assert all(c not in viewer for c in ['%','+','&','\\'])and parameter.count('#')==0;v=urllib.parse.urlsplit(parameter);assert parameter.startswith('https://')and v.scheme=='https'and v.netloc=='bl.digirati.io'and v.username is None and v.password is None and v.port is None and v.query==v.fragment==''and v.path.startswith('/iiif/ark:/81055/');suffix=v.path[len('/iiif/ark:/81055/'):];assert re.fullmatch(r'[A-Za-z0-9._:-]{1,128}',suffix)
 vs,ve=m.span(4);ps=vs+viewer.index('#?manifest=')+len('#?manifest=');pe=ve;assert text[ps:pe]==parameter
 def literal(value,start,end):
  bs=len(text[:start].encode('utf8'));be=len(text[:end].encode('utf8'));assert text[start:end]==value and raw[bs:be]==value.encode('ascii');return dict(literal=value,Unicode_scalar_span=[start,end],UTF8_byte_span=[bs,be])
 return dict(status='QUALIFIED_RENDERED_FIELD',field_UTF8_bytes=len(raw),field_SHA256=hashlib.sha256(raw).hexdigest(),line_labels=[m[1],m[2]],line_numbers=[first,second],tool_link_label=m[3],tool_link_id=link,display_host=host,viewer_URI=literal(viewer,vs,ve),manifest_parameter_URI=literal(parameter,ps,pe),primary=viewer==s['expected_viewer']and parameter==s['expected_parameter']and link==s['expected_link_id'],no_URL_construction_or_decoding=True,displayed_strings_not_origin_href_or_availability=True)
