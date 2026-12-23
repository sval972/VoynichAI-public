"""pypdf strict resource-object DFS; resource declarations, never glyph programs."""
import math
from tools import E1091_io as io
from tools.E1089_font_A import font_record
def inspect(path,count,s):
    from pypdf import PdfReader,__version__
    from pypdf.generic import DictionaryObject,IndirectObject,NullObject
    raw=path.read_bytes();assert raw.startswith(b'%PDF-')and b'%%EOF'in raw[-1024:];private=dict(engine='pypdf',version=__version__,resource_containers=[],font_declarations=[],XObject_edges=[],graphics_states=[],whole_supported_graph_claim=False,font_programs_decoded=0,document_text_APIs=0);fonts={};visited=set();active=set();containers=set();declarations=0
    def resolve(v):return v.get_object()if hasattr(v,'get_object')else v
    def dictionary(v):
        d=resolve(v)
        if not isinstance(d,DictionaryObject):io.refuse('NON_DICTIONARY_RESOURCE')
        return d
    def font(ref,alias,where):
        nonlocal declarations
        if not isinstance(ref,IndirectObject):io.refuse('DIRECT_FONT_ENTRY')
        x=ref.idnum
        if type(x)is not int or x<1:io.refuse('FONT_XREF')
        declarations+=1
        if declarations>s['font_declaration_cap']:io.refuse('FONT_DECLARATION_CAP')
        obj=dictionary(ref)
        if '/Resources'in obj and dictionary(obj['/Resources']):io.refuse('NONEMPTY_FONT_RESOURCES')
        try:v=font_record(ref,alias)
        except Exception as e:v=dict(classification='UNSUPPORTED_FONT_PROFILE',private_error_class=type(e).__name__)
        classification=v['classification'];private['font_declarations'].append(dict(index=declarations,resource_path=where+'/Font',container_path=where,alias=str(alias),xref=x,metadata=v))
        if x in fonts and fonts[x]!=classification:io.refuse('CONFLICTING_FONT_CLASSIFICATION')
        fonts[x]=classification
        if len(fonts)>s['unique_font_cap']:io.refuse('UNIQUE_FONT_CAP')
    def visit(resources,where,depth,identity):
        if depth>s['resource_depth_cap']:io.refuse('RESOURCE_DEPTH_CAP')
        if identity in active:io.refuse('FORM_RESOURCE_CYCLE')
        if identity in visited:return
        active.add(identity);containers.add(identity)
        if len(containers)>s['resource_container_cap']:io.refuse('RESOURCE_CONTAINER_CAP')
        r=dictionary(resources);keys=[str(k)for k in r];private['resource_containers'].append(dict(index=len(containers),identity=list(identity),resource_path=where,depth=depth,keys=keys,Font_aliases=[str(k)for k in dictionary(r.get('/Font',DictionaryObject()))],XObject_aliases=[str(k)for k in dictionary(r.get('/XObject',DictionaryObject()))]))
        if set(keys)-{'/Font','/XObject','/ExtGState','/ColorSpace','/ProcSet','/Properties','/Pattern'}:io.refuse('UNKNOWN_RESOURCE_CATEGORY')
        if '/Pattern'in r and dictionary(r['/Pattern']):io.refuse('NONEMPTY_PATTERN_RESOURCES')
        for alias,value in dictionary(r.get('/Font',DictionaryObject())).items():font(value,alias,where)
        for alias,state in dictionary(r.get('/ExtGState',DictionaryObject())).items():
            state=dictionary(state);selection=resolve(state['/Font'])if '/Font'in state else None;has=selection is not None and not isinstance(selection,NullObject);private['graphics_states'].append(dict(resource_path=where,alias=str(alias),Font_selection_present=has))
            if has:io.refuse('EXTGSTATE_FONT_SELECTION')
        for alias,ref in dictionary(r.get('/XObject',DictionaryObject())).items():
            if not isinstance(ref,IndirectObject):io.refuse('DIRECT_XOBJECT_ENTRY')
            obj=dictionary(ref);kind=str(obj.get('/Subtype',''));x=ref.idnum;private['XObject_edges'].append(dict(resource_path=where,alias=str(alias),xref=x,subtype=kind))
            if kind=='/Image':continue
            if kind!='/Form':io.refuse('UNSUPPORTED_XOBJECT_SUBTYPE')
            if '/Resources'not in obj:io.refuse('FORM_RESOURCES_MISSING')
            visit(obj['/Resources'],where+'/XObject/'+str(alias),depth+1,('FORM',x))
        active.remove(identity);visited.add(identity)
    with path.open('rb')as stream:
        doc=PdfReader(stream,strict=True);assert not doc.is_encrypted and len(doc.pages)==count and count>=2;p=doc.pages[1];media=[float(x)for x in p.mediabox];crop=[float(x)for x in p.cropbox];rotation=p.get('/Rotate',0);assert all(math.isfinite(v)and abs(v)<=1e6 for v in media+crop)and media[0]<=crop[0]<crop[2]<=media[2]and media[1]<=crop[1]<crop[3]<=media[3]and isinstance(rotation,(int,float))and type(rotation)is not bool and math.isfinite(rotation)and rotation%90==0
        private.update(MediaBox_as_parsed=media,CropBox_as_parsed=crop,rotation_as_parsed=rotation,resource_declarations_visited_once_per_object_all_alias_edges_retained=True)
        reason=None
        try:
            current=p.indirect_reference;parents=set();resources=None
            while resources is None:
                if not isinstance(current,IndirectObject)or current.idnum in parents or len(parents)>=s['resource_container_cap']:io.refuse('PAGE_PARENT_CYCLE_OR_CAP')
                parents.add(current.idnum);node=dictionary(current)
                if '/Resources'in node:resources=node['/Resources'];break
                if '/Parent'not in node:resources=DictionaryObject();break
                current=node.get('/Parent')
            private['page_resource_parent_xrefs_visited']=sorted(parents)
            visit(resources,'PAGE2',0,('PAGE',p.indirect_reference.idnum))
        except io.UnsupportedGraph as e:reason=str(e)
        private.update(whole_supported_graph_claim=reason is None,profile_refusal=reason,private_trace_complete=reason is None)
    return dict(common=io.common(count,fonts,reason),private=private)
