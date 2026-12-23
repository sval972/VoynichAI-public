"""Separate xref/canonical-resource traversal plus full page-font API crosscheck."""
import math
from tools import E1091_io as io
from tools.E1091_canonical_B import parse,Ref,Name
from tools.E1089_font_B import font_record
def inspect(path,count,s):
    import pymupdf
    raw=path.read_bytes();assert raw.startswith(b'%PDF-')and b'%%EOF'in raw[-1024:];private=dict(engine='MuPDF',version=pymupdf.VersionBind,xref_queries=[],resource_containers=[],font_declarations=[],XObject_edges=[],graphics_states=[],full_page_font_tuples=None,font_programs_decoded=0,document_text_APIs=0);seen=set();stack=set();font_refs=set();declarations=0
    with pymupdf.open(path)as doc:
        assert doc.is_pdf and not doc.is_repaired and not doc.is_encrypted and not doc.needs_pass and doc.xref_get_key(-1,'Encrypt')[0]=='null'and doc.page_count==count and count>=2;p=doc[1];media=list(p.mediabox);crop=list(p.cropbox);rect=list(p.rect);assert all(math.isfinite(v)and abs(v)<=1e6 for v in media+crop+rect)and all(b[0]<b[2]and b[1]<b[3]for b in [media,crop,rect])and type(p.rotation)is int and p.rotation in [0,90,180,270];private.update(MediaBox_as_returned=media,CropBox_as_returned=crop,display_rect_as_returned=rect,effective_rotation_as_returned=p.rotation)
        def query(x,key):
            if type(x)is not int or not 0<x<doc.xref_length():io.refuse('XREF_BOUNDS')
            t,v=doc.xref_get_key(x,key)
            if type(t)is not str or type(v)is not str or len(v.encode('utf8'))>s['query_cap']:io.refuse('XREF_QUERY_CAP')
            private['xref_queries'].append(dict(xref=x,key=key,returned_type=t,returned_value=v))
            if t=='null':return None
            if t in ['dict','array','xref','name','int','float','bool']:return parse(v,s['query_cap'])
            io.refuse('UNSUPPORTED_XREF_QUERY_TYPE')
        def dictionary(v):
            if type(v)is Ref:
                x=v[0]
                if not 0<x<doc.xref_length()or doc.xref_is_stream(x):io.refuse('RESOURCE_DICT_XREF')
                text=doc.xref_object(x,compressed=False)
                if len(text.encode('utf8'))>s['query_cap']:io.refuse('RESOURCE_DICT_CAP')
                private['xref_queries'].append(dict(xref=x,key='WHOLE_RESOURCE_DICTIONARY',returned_type='dict',returned_value=text));v=parse(text,s['query_cap'])
            if type(v)is not dict:io.refuse('NON_DICTIONARY_RESOURCE')
            return v
        def visit(resources,where,depth,identity):
            nonlocal declarations
            if depth>s['resource_depth_cap']:io.refuse('RESOURCE_DEPTH_CAP')
            if identity in stack:io.refuse('FORM_RESOURCE_CYCLE')
            if identity in seen:return
            stack.add(identity)
            if len(seen)+len(stack)>s['resource_container_cap']:io.refuse('RESOURCE_CONTAINER_CAP')
            r=dictionary(resources);keys=list(r);private['resource_containers'].append(dict(identity=list(identity),resource_path=where,depth=depth,keys=keys,Font_aliases=[str(k)for k in dictionary(r.get('Font',{}))],XObject_aliases=[str(k)for k in dictionary(r.get('XObject',{}))]))
            if set(keys)-{'Font','XObject','ExtGState','ColorSpace','ProcSet','Properties','Pattern'}:io.refuse('UNKNOWN_RESOURCE_CATEGORY')
            if 'Pattern'in r and dictionary(r['Pattern']):io.refuse('NONEMPTY_PATTERN_RESOURCES')
            for alias,ref in dictionary(r.get('Font',{})).items():
                if type(ref)is not Ref:io.refuse('DIRECT_FONT_ENTRY')
                x=ref[0]
                if not 0<x<doc.xref_length():io.refuse('FONT_XREF')
                declarations+=1
                if declarations>s['font_declaration_cap']:io.refuse('FONT_DECLARATION_CAP')
                nested=query(x,'Resources')
                if nested is not None and dictionary(nested):io.refuse('NONEMPTY_FONT_RESOURCES')
                private['font_declarations'].append(dict(index=declarations,resource_path=where+'/Font',container_path=where,alias=str(alias),xref=x));font_refs.add(x)
                if len(font_refs)>s['unique_font_cap']:io.refuse('UNIQUE_FONT_CAP')
            for alias,ref in dictionary(r.get('ExtGState',{})).items():
                state=dictionary(ref);has=state.get('Font')is not None;private['graphics_states'].append(dict(resource_path=where,alias=str(alias),Font_selection_present=has))
                if has:io.refuse('EXTGSTATE_FONT_SELECTION')
            for alias,ref in dictionary(r.get('XObject',{})).items():
                if type(ref)is not Ref:io.refuse('DIRECT_XOBJECT_ENTRY')
                x=ref[0];kind=query(x,'Subtype');private['XObject_edges'].append(dict(resource_path=where,alias=str(alias),xref=x,subtype=str(kind)))
                if type(kind)is Name and kind=='Image':continue
                if type(kind)is not Name or kind!='Form':io.refuse('UNSUPPORTED_XOBJECT_SUBTYPE')
                nested=query(x,'Resources')
                if nested is None:io.refuse('FORM_RESOURCES_MISSING')
                visit(nested,where+'/XObject/'+str(alias),depth+1,('FORM',x))
            stack.remove(identity);seen.add(identity)
        reason=None;fonts={}
        try:
            current=p.xref;parents=set();resources=None
            while resources is None:
                if current in parents or len(parents)>=s['resource_container_cap']:io.refuse('PAGE_PARENT_CYCLE_OR_CAP')
                parents.add(current);resources=query(current,'Resources')
                if resources is not None:break
                parent=query(current,'Parent')
                if parent is None:resources={};break
                if type(parent)is not Ref:io.refuse('PAGE_PARENT_REFERENCE')
                current=parent[0]
            visit(resources,'PAGE2',0,('PAGE',p.xref));tuples=p.get_fonts(full=True);private['full_page_font_tuples']=[list(v)for v in tuples]
            if any(type(v[0])is not int or v[0]<1 for v in tuples)or {v[0]for v in tuples}!=font_refs:io.refuse('FULL_FONT_API_XREF_SET_DISAGREEMENT')
            private['font_metadata']=[]
            for entry in tuples:
                try:record=font_record(doc,entry)
                except Exception as e:record=dict(classification='UNSUPPORTED_FONT_PROFILE',private_error_class=type(e).__name__)
                x=entry[0];classification=record['classification'];private['font_metadata'].append(dict(xref=x,metadata=record))
                if x in fonts and fonts[x]!=classification:io.refuse('CONFLICTING_FONT_CLASSIFICATION')
                fonts[x]=classification
        except (io.UnsupportedGraph,ValueError)as e:reason=str(e)if isinstance(e,io.UnsupportedGraph)else'UNSUPPORTED_CANONICAL_METADATA_SYNTAX'
        private.update(whole_supported_graph_claim=reason is None,profile_refusal=reason,private_trace_complete=reason is None,resource_declarations_visited_once_per_object_all_alias_edges_retained=True)
    return dict(common=io.common(count,fonts,reason),private=private)
