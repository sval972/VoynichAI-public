"""Independent literal check of controlled owned objects, not arbitrary PDF syntax."""
import re
def check(raw,oracle):
    assert type(raw)is bytes and len(raw)<1048576 and raw.startswith(b'%PDF-')and raw.rstrip().endswith(b'%%EOF')
    objects={int(m[1]):m[2]for m in re.finditer(rb'(?ms)^([1-9][0-9]*) 0 obj\s*\n(.*?)\nendobj',raw)}
    assert len(objects)>=5 and sum(bool(re.search(rb'/Type\s*/Page\b',v))for v in objects.values())==2
    assert oracle['page2_xref']in objects and re.search(rb'/Type\s*/Page\b',objects[oracle['page2_xref']])
    for x in oracle['font_xrefs']:assert type(x)is int and x in objects and b'/Type /Font'in objects[x]
    for x in oracle['form_xrefs']:assert type(x)is int and x in objects and b'/Subtype /Form'in objects[x]and b'/Type /XObject'in objects[x]
    for left,key,right in oracle['literal_links']:
        assert type(left)is type(right)is int and type(key)is str and re.search(re.escape(key.encode('ascii'))+rb'\s+'+str(right).encode('ascii')+rb'\s+0\s+R\b',objects[left])
    if oracle['kind']=='inherited':assert b'/Resources'not in objects[oracle['page2_xref']]and b'/Resources'in objects[oracle['parent_xref']]
    if oracle['kind']=='direct_font':assert re.search(rb'/F1\s*<<',objects[oracle['page2_xref']])
    if oracle['kind']=='pattern':assert b'/Pattern'in objects[oracle['page2_xref']]
    if oracle['kind']=='ext_font':assert any(b'/Font ['in obj for obj in objects.values())
    if oracle['kind']=='type3_resources':assert any(b'/Subtype /Type3'in obj and b'/Resources'in obj for obj in objects.values())
    return True
