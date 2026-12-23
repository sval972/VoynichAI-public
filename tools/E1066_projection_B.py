"""Independent whole UTF8byte delimiter scanner; no regex/URI producer imports."""
import hashlib,string
def inspect(data,spec):
 if type(data)!=bytes or not 0<len(data)<=spec['body_cap']:raise ValueError('FIELD_CAP')
 text=data.decode('utf8');assert text.encode('utf8')==data and b'\r'not in data;lines=data.split(b'\n');assert len(lines)==2
 left,sep,tail=lines[0].partition(b': Digitised Content:');assert sep and tail==b''and left.startswith(b'L');n1=left[1:];assert n1 and all(48<=c<=57 for c in n1)
 head,sep,body=lines[1].partition(b':     ');assert sep and head.startswith(b'L');n2=head[1:];assert n2 and all(48<=c<=57 for c in n2)and int(n2)==int(n1)+1
 openmark='【'.encode();dagger='†'.encode();external='⧉'.encode();closemark='】'.encode();assert body.startswith(openmark)and body.endswith(closemark)
 idbytes,sep,rest=body[len(openmark):].partition(dagger);assert sep and idbytes and all(48<=c<=57 for c in idbytes)and int(idbytes)>0
 outer,sep,ending=rest.partition(external+dagger);assert sep and ending==b'iiif.bl.uk'+closemark and all(33<=c<=126 for c in outer)
 prefix=b'https://iiif.bl.uk/uv/#?manifest=';assert outer.startswith(prefix);parameter=outer[len(prefix):];innerprefix=b'https://bl.digirati.io/iiif/ark:/81055/';assert parameter.startswith(innerprefix);resource=parameter[len(innerprefix):];allowed=set((string.ascii_letters+string.digits+'._:-').encode());assert 1<=len(resource)<=128 and all(c in allowed for c in resource)
 bs=len(lines[0])+1+len(head)+len(b':     ')+len(openmark)+len(idbytes)+len(dagger);be=bs+len(outer);ps=bs+len(prefix);pe=be
 def occurrence(value,a,b):
  assert data[a:b]==value;start=len(data[:a].decode('utf8'));end=len(data[:b].decode('utf8'));v=value.decode('ascii');assert text[start:end]==v;return dict(literal=v,Unicode_scalar_span=[start,end],UTF8_byte_span=[a,b])
 viewer=outer.decode('ascii');inner=parameter.decode('ascii');return dict(status='QUALIFIED_RENDERED_FIELD',field_UTF8_bytes=len(data),field_SHA256=hashlib.sha256(data).hexdigest(),line_labels=[n1.decode(),n2.decode()],line_numbers=[int(n1),int(n2)],tool_link_label=idbytes.decode(),tool_link_id=int(idbytes),display_host='iiif.bl.uk',viewer_URI=occurrence(outer,bs,be),manifest_parameter_URI=occurrence(parameter,ps,pe),primary=viewer==spec['expected_viewer']and inner==spec['expected_parameter']and int(idbytes)==spec['expected_link_id'],no_URL_construction_or_decoding=True,displayed_strings_not_origin_href_or_availability=True)
