"""Conservative resource inventory; font names never establish glyph identity."""
from hashlib import sha256
def dereference(obj):return obj.get_object() if hasattr(obj,'get_object') else obj
def identity(ref):return [ref.idnum,ref.generation] if hasattr(ref,'idnum') else None
def font_metadata(ref):
    font=dereference(ref);desc=dereference(font.get('/FontDescriptor'));embedded=[]
    if desc:
        for key in ['/FontFile','/FontFile2','/FontFile3']:
            if key in desc:
                raw=dereference(desc[key]).get_data();embedded.append(dict(key=key,decoded_stream_sha256=sha256(raw).hexdigest(),decoded_bytes=len(raw)))
    cmap=dereference(font.get('/ToUnicode'))
    return dict(global_font_object=identity(ref),BaseFont=str(font.get('/BaseFont')),Subtype=str(font.get('/Subtype')),Encoding_description=str(font.get('/Encoding')),ToUnicode_decoded_sha256=None if cmap is None else sha256(cmap.get_data()).hexdigest(),embedded_font_streams=embedded)
def inventory(resources,path=(),active=()):
    if len(path)>16:raise ValueError('Resource nesting exceeds fixed16')
    resources=dereference(resources);rows=[]
    if not resources:return rows
    fonts=dereference(resources.get('/Font'))
    if fonts:
        for name in fonts:
            ref=fonts.raw_get(name) if hasattr(fonts,'raw_get') else fonts[name];rows.append(dict(resource_path=list(path),resource_name=str(name),**font_metadata(ref)))
    forms=dereference(resources.get('/XObject'))
    if forms:
        for name in forms:
            ref=forms.raw_get(name) if hasattr(forms,'raw_get') else forms[name];form=dereference(ref)
            if form.get('/Subtype')!='/Form':continue
            key=tuple(identity(ref)) if identity(ref) else ('DIRECT',id(form))
            if key in active:raise ValueError('Cyclic resource tree; do not assume resolved')
            if '/Resources' in form:rows.extend(inventory(form['/Resources'],path+(str(name),),active+(key,)))
    return rows
def resolve_font(name,rows):
    candidates=[r['global_font_object'] for r in rows if r['resource_name']==name]
    unique=sorted({tuple(c) for c in candidates if c is not None})
    if candidates and all(c is not None for c in candidates) and len(unique)==1:return dict(status='UNIQUE_GLOBAL_OBJECT_ACROSS_REACHABLE_SCOPES',global_font_object=list(unique[0]),candidates=[list(x) for x in unique])
    return dict(status='AMBIGUOUS_OR_UNRESOLVED_FONT',global_font_object=None,candidates=[list(x) for x in unique],has_direct_font=any(c is None for c in candidates))
class FontState:
    def __init__(self):self.font=None;self.size=None;self.stack=[]
    def before(self,operator,args):
        if operator in [b'q',b'Do']:self.stack.append((operator,self.font,self.size))
        elif operator==b'Q':
            if not self.stack or self.stack[-1][0]!=b'q':raise ValueError('Unbalanced graphics font state')
            _,self.font,self.size=self.stack.pop()
        elif operator==b'Tf':self.font=str(args[0]);self.size=float(args[1])
    def after(self,operator):
        if operator==b'Do':
            if not self.stack or self.stack[-1][0]!=b'Do':raise ValueError('Unbalanced form font state')
            _,self.font,self.size=self.stack.pop()
