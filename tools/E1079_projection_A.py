"""IIIF metadata witness A: field validators and regex marker comparison."""
import json,re

def inspect(raw,s):
    assert type(raw)is bytes and len(raw)<=s['body_cap']
    text=raw.decode('utf8','strict');assert all(not 0xD800<=ord(c)<=0xDFFF for c in text)
    def pairs(rows):
        d={}
        for k,v in rows:
            assert k not in d;d[k]=v
        return d
    def refuse(v):raise ValueError('Nonfinite JSON')
    d=json.loads(text,object_pairs_hook=pairs,parse_constant=refuse)
    def scalar_tree(v):
        if isinstance(v,str):assert all(not 0xD800<=ord(c)<=0xDFFF for c in v)
        elif type(v)is list:
            for x in v:scalar_tree(x)
        elif type(v)is dict:
            for k,x in v.items():scalar_tree(k);scalar_tree(x)
        elif type(v)is float:
            import math
            assert math.isfinite(v)
    scalar_tree(d);assert type(d)is dict
    def encoded(v):return json.dumps(v,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')
    context=d.get('@context');contexts=[context]if type(context)is str else context
    assert type(contexts)is list and 1<=len(contexts)<=8 and all(type(x)is str for x in contexts)and len(encoded(context))<=1024
    versions={v for x in contexts for v in [2,3]if x in [f'http://iiif.io/api/presentation/{v}/context.json',f'https://iiif.io/api/presentation/{v}/context.json']}
    assert len(versions)==1;version=next(iter(versions));assert all(not('iiif.io/api/presentation/'in x)or x in [f'http://iiif.io/api/presentation/{version}/context.json',f'https://iiif.io/api/presentation/{version}/context.json']for x in contexts)
    def ident(v):assert type(v)is str and 0<len(v)<=2048 and v.isascii();return v
    def label(value,present):
        if not present:return None,[]
        assert len(encoded(value))<=2048
        if type(value)is str:return value,[dict(path=[],text=value)]
        strings=[]
        if version==3:
            assert type(value)is dict
            for key in sorted(value):
                vals=value[key];assert type(vals)is list and all(type(x)is str for x in vals)
                strings.extend(dict(path=[key,i],text=x)for i,x in enumerate(vals))
        else:
            vals=value if type(value)is list else[value]
            for i,x in enumerate(vals):
                assert type(x)is dict and set(x)<= {'@value','@language'}and '@value'in x and type(x['@value'])is str
                if '@language'in x:assert type(x['@language'])is str
                strings.append(dict(path=([i]if type(value)is list else[])+['@value'],text=x['@value']))
        return value,strings
    assert d.get('@type'if version==2 else'type')==('sc:Manifest'if version==2 else'Manifest')
    rootid=ident(d.get('@id'if version==2 else'id'));rootlabel,strings=label(d.get('label'),'label'in d)
    matches=[]
    for item in strings:
        for m in re.finditer(r'(?<![A-Za-z0-9])Add[ \t\r\n]*MS[ \t\r\n]*10037(?![A-Za-z0-9])',item['text'],re.I|re.ASCII):matches.append(dict(path=item['path'],span=list(m.span()),literal=m[0]))
    marker=None if 'label'not in d else bool(matches)
    if version==2:
        seq=d.get('sequences');assert type(seq)is list and len(seq)==1 and type(seq[0])is dict
        canvases=seq[0].get('canvases')
    else:canvases=d.get('items')
    assert type(canvases)is list and 1<=len(canvases)<=s['canvas_cap'];ledger=[];ids=set()
    for i,c in enumerate(canvases):
        assert type(c)is dict and c.get('@type'if version==2 else'type')==('sc:Canvas'if version==2 else'Canvas')
        cid=ident(c.get('@id'if version==2 else'id'));assert cid not in ids;ids.add(cid);clabel,_=label(c.get('label'),'label'in c)
        for name in ['width','height']:
            if name in c:assert type(c[name])is int and 1<=c[name]<=1000000
        ledger.append(dict(index=i,id=cid,label=clabel,label_present='label'in c,width=c.get('width'),width_present='width'in c,height=c.get('height'),height_present='height'in c))
    rights={k:k in d for k in ['rights','license','attribution','requiredStatement']}
    summary=dict(version=version,raw_context=context,raw_root_label=rootlabel,root_label_present='label'in d,raw_root_id=rootid,root_id_equals_requested=rootid==s['url'],shelfmark_marker=marker,marker_matches=matches,canvas_count=len(ledger),dimensions_complete=all(x['width_present']and x['height_present']for x in ledger),rights_field_presence=rights)
    assert len(encoded(summary))<=s['summary_payload_cap']
    return dict(status='SUPPORTED_MANIFEST_METADATA',primary=(marker if rootid==s['url']else False),summary=summary,canvases=ledger)
