"""Two exact URI-layer proofs from the completed annotation, no raw catalogue replay."""
import urllib.parse

def A(viewer,target):
    assert type(viewer)is str and type(target)is str and len(viewer)<=4096
    u=urllib.parse.urlsplit(viewer);assert u.scheme=='https'and u.netloc=='iiif.bl.uk'and u.path=='/uv/'and not u.query and u.fragment.startswith('?manifest=')
    marker='#?manifest=';assert viewer.count(marker)==1
    start=viewer.index(marker)+len(marker);value=viewer[start:];assert value==target and value.startswith('https://bl.digirati.io/iiif/ark:/81055/')and not any(c in viewer for c in ['%','+','&','\\'])
    v=urllib.parse.urlsplit(value);assert v.scheme=='https'and v.netloc=='bl.digirati.io'and not v.query and not v.fragment and v.username is None and v.password is None and v.port is None
    assert viewer.isascii()and all(33<=ord(c)<=126 for c in viewer)
    return dict(viewer_URI=viewer,parameter_URI=value,Unicode_scalar_span=[start,len(viewer)],UTF8_byte_span=[len(viewer[:start].encode('utf8')),len(viewer.encode('utf8'))],no_construction_or_decoding=True)

def B(outer,expected):
    assert type(outer)==str and type(expected)==str
    data=outer.encode('utf8');prefix=b'https://iiif.bl.uk/uv/#?manifest=';assert 0<len(data)<=4096 and data.startswith(prefix)and data.count(b'#')==1
    body=data[len(prefix):];root=b'https://bl.digirati.io/iiif/ark:/81055/';assert body.startswith(root)and body==expected.encode('ascii')and all(33<=n<=126 for n in data)and all(x not in data for x in [b'%',b'+',b'&',b'\\'])
    assert b'?'not in body and b'#'not in body and b'@'not in body.split(b'/',3)[2]and body.split(b'/',3)[2]==b'bl.digirati.io'
    return dict(viewer_URI=outer,parameter_URI=body.decode('ascii'),Unicode_scalar_span=[len(data[:len(prefix)].decode('utf8')),len(outer)],UTF8_byte_span=[len(prefix),len(data)],no_construction_or_decoding=True)

def qualify_and_record():
    import copy
    from tools.E896_common import read,write,sha,now
    s=read('data/metadata/E1079_input_spec.json');target='https://bl.digirati.io/iiif/ark:/81055/OWNED.1';outer='https://iiif.bl.uk/uv/#?manifest='+target;assert A(outer,target)==B(outer,target);checks=1
    for value,expected in [(outer+'TAIL',target),(outer,target+'TAIL'),(outer.replace('https://iiif.bl.uk','http://iiif.bl.uk'),target),(outer.replace('iiif.bl.uk','IIIF.BL.UK'),target),(outer.replace('#?manifest=','#?manifest=%'),target),(outer+'&x=1',target),(outer+' ',target),(outer.replace('/uv/','/viewer/'),target),(outer.replace('bl.digirati.io','bl.digirati.io.evil.invalid'),target),(outer.replace('/OWNED.1','/%4fWNED.1'),target)]:
        outcomes=[]
        for f in [A,B]:
            try:f(value,expected);ok=True
            except Exception:ok=False
            outcomes.append(ok)
        assert outcomes==[False,False];checks+=1
    annotation='results/E1078/v1/semantic_assessment.json';a=read(annotation);assert a['flags']['record_specific_digital_pointer']is True and a['digital_URI']==s['source_parent_viewer_URI']
    left=A(a['digital_URI'],s['url']);right=B(a['digital_URI'],s['url']);assert left==right
    write('data/metadata/E1079_parameter_origin_proof.json',dict(utc=now(),status='PASS_EXACT_LITERAL_PARAMETER_SUBSTRING',owned_cases=checks,whole_proofs_identical=True,proof=left,annotation=annotation,annotation_SHA256=sha(annotation),original_annotation_unchanged=True,no_raw_source_or_new_source_view=True,new_network_requests=0))
    return checks
