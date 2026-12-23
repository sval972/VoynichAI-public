"""Source-free owned diagnostic; no real source document callbacks."""
import json,re
from tools import E1089_io as prior
R=prior.R;BASE='results/E1090/v1';FREEZE='data/metadata/E1090_code_freeze.json';REG='data/metadata/E1090_preregistration.json';read=prior.read;write=prior.write;sha=prior.sha;now=prior.now;local=prior.local
NAMES=['control','nested_standard','nested_unsupported']
def verify():
    assert prior.verify();f=read(FREEZE);assert prior.verify_map(f['bindings']);return True
def owned(path):
    p=local(path);assert p.is_relative_to(local(BASE+'/owned'));return p
def oracle_check(raw,oracle):
    assert type(raw)is bytes and len(raw)<65536 and raw.startswith(b'%PDF-')and raw.rstrip().endswith(b'%%EOF')
    objects={int(m[1]):m[2]for m in re.finditer(rb'(?ms)^([1-9][0-9]*) 0 obj\s*\n(.*?)\nendobj',raw)}
    assert sum(bool(re.search(rb'/Type\s*/Page\b',v))for v in objects.values())==2
    page=objects[oracle['page2_xref']];font=objects[oracle['font_xref']];assert b'/Type /Page\n'in page and re.search(rb'/MediaBox\s*\[\s*0(?:\.0+)?\s+0(?:\.0+)?\s+100(?:\.0+)?\s+100(?:\.0+)?\s*\]',page)
    expected=b'Helvetica'if oracle['name']!='nested_unsupported'else b'E1090UnembeddedFont';sub=b'Type1'if oracle['name']!='nested_unsupported'else b'TrueType'
    assert b'/BaseFont /'+expected in font and b'/Subtype /'+sub in font and not any(k in font for k in [b'/FontDescriptor',b'/FontFile'])
    ref=str(oracle['font_xref']).encode()+b' 0 R'
    if oracle['name']=='control':assert b'/Font <<'in page and b'/F1 '+ref in page and b'/XObject'not in page and oracle['form_xref']is None
    else:
        form=objects[oracle['form_xref']];assert b'/Font'not in page and b'/XObject <<'in page and b'/Fm '+str(oracle['form_xref']).encode()+b' 0 R'in page
        assert b'/Subtype /Form'in form and b'/Font <<'in form and b'/Fbad '+ref in form and b'/Fm Do'in raw and b'/Fbad 12 Tf'in form
    return True
def assess(witnesses):
    from tools.E1089_driver import font_inventory
    assert type(witnesses)is dict and set(witnesses)=={'A','B'}
    for role,records in witnesses.items():
        assert type(records)is dict and set(records)==set(NAMES)
        for name,v in records.items():assert type(v)is dict and set(v)=={'common','private'}and font_inventory(v['private'],v['common'],role,2,read(prior.SPEC))
    controls=[witnesses[r]['control']for r in ['A','B']]
    if any(v['private']['font_count']!=1 or v['common']['all_page2_fonts_supported']is not True for v in controls):return None
    a=witnesses['A']['nested_unsupported'];b=witnesses['B']['nested_unsupported']
    return bool(a['private']['font_count']==0 and a['common']['all_page2_fonts_supported']is True and b['private']['font_count']>=1 and b['common']['all_page2_fonts_supported']is False and any(v['classification']=='UNSUPPORTED_FONT_PROFILE'for v in b['private']['fonts']))
