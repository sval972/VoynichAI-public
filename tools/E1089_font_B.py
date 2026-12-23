"""Independent MuPDF font/xref metadata traversal; source programs/text not exported."""
import re,math
STANDARD=frozenset(['Helvetica','Helvetica-Bold','Helvetica-Oblique','Helvetica-BoldOblique','Times-Roman','Times-Bold','Times-Italic','Times-BoldItalic','Courier','Courier-Bold','Courier-Oblique','Courier-BoldOblique','Symbol'])
def ref(value,doc):
    m=re.fullmatch(r'\s*([1-9][0-9]*)\s+([0-9]+)\s+R\s*',value,re.ASCII);assert m and 0<int(m[1])<doc.xref_length()and 0<=int(m[2])<=65535;return int(m[1])
def font_record(doc,entry):
    assert type(entry)in [tuple,list]and len(entry)in [6,7];xref,extension,kind,base,resource,encoding=entry[:6];assert type(xref)is int and type(base)is str and type(kind)is str
    classification='UNSUPPORTED_FONT_PROFILE';queries=[];programs=[];childtype=None;charprocs=False
    def query(x,key):
        t,v=doc.xref_get_key(x,key);assert type(t)is str and type(v)is str and len(v)<=65536;queries.append(dict(xref=x,key=key,returned_type=t,returned_value=v));return t,v
    if xref>0:
        assert xref<doc.xref_length();target=xref
        if kind=='Type0':
            t,v=query(xref,'DescendantFonts');assert t=='array';m=re.fullmatch(r'\[\s*([1-9][0-9]*\s+[0-9]+\s+R)\s*\]',v,re.ASCII);assert m;target=ref(m[1],doc);childtype=query(target,'Subtype');assert childtype[0]=='name'and childtype[1]in ['/CIDFontType0','/CIDFontType2','CIDFontType0','CIDFontType2']
        t,v=query(target,'FontDescriptor')
        if t=='xref':
            descriptor=ref(v,doc)
            for key in ['FontFile','FontFile2','FontFile3']:
                tt,vv=query(descriptor,key)
                if tt!='null':programs.append(dict(key=key,returned_type=tt,stream_declared=tt=='xref'and doc.xref_is_stream(ref(vv,doc))))
        elif t not in ['null']:return dict(font_tuple_as_returned=list(entry),xref_queries=queries,classification=classification,reason='UNSUPPORTED_DIRECT_OR_AMBIGUOUS_DESCRIPTOR')
        if kind=='Type3':
            t,v=query(xref,'CharProcs')
            if t=='xref':v=doc.xref_object(ref(v,doc));assert len(v)<=65536
            charprocs=t in ['dict','xref']and v.lstrip().startswith('<<')and re.sub(r'\s+','',v)!='<<>>'
            if charprocs and not programs:classification='EMBEDDED_TYPE3_CHARPROCS_DECLARED'
        elif kind in ['Type1','MMType1','TrueType','Type0']:
            if len(programs)==1 and programs[0]['stream_declared']:classification='EMBEDDED_FONT_PROGRAM_DECLARED'
            elif not programs and kind in ['Type1','TrueType']and base in STANDARD:classification='STANDARD_FONT_SUBSTITUTE_DECLARED'
    elif xref==0 and kind in ['Type1','TrueType']and base in STANDARD:classification='STANDARD_FONT_SUBSTITUTE_DECLARED'
    return dict(font_tuple_as_returned=list(entry),xref_queries=queries,descendant_subtype_query=childtype,font_program_fields=programs,Type3_nonempty_CharProcs_declared=charprocs,classification=classification,embedding_is_metadata_declaration_only=True)
def inspect(path,count,s):
    import pymupdf
    raw=path.read_bytes();assert raw.startswith(b'%PDF-')and b'%%EOF'in raw[-1024:]
    with pymupdf.open(path)as doc:
        assert doc.is_pdf and not doc.is_repaired and not doc.is_encrypted and not doc.needs_pass and doc.xref_get_key(-1,'Encrypt')[0]=='null'and doc.page_count==count and count>=2;p=doc[1];media=list(p.mediabox);crop=list(p.cropbox);rect=list(p.rect);rotation=p.rotation
        assert all(math.isfinite(v)and abs(v)<=1e6 for v in media+crop+rect)and all(b[0]<b[2]and b[1]<b[3]for b in [media,crop,rect])and type(rotation)is int and rotation in [0,90,180,270]
        entries=p.get_fonts(full=True);assert len(entries)<=s['font_cap'];rows=[]
        for i,v in enumerate(entries):
            try:record=font_record(doc,v)
            except Exception as e:record=dict(font_tuple_as_returned=list(v),classification='UNSUPPORTED_FONT_PROFILE',private_error_class=type(e).__name__,unresolved_metadata_preserved_as_unknown=True)
            rows.append(dict(index=i+1,**record))
    supported=all(v['classification']!='UNSUPPORTED_FONT_PROFILE'for v in rows)
    return dict(common=dict(format='PDF',page_count=count,physical_PDF_page=2,all_page2_fonts_supported=supported,source_viewport_supported=True),private=dict(engine='MuPDF',version=pymupdf.VersionBind,MediaBox_as_returned=media,CropBox_as_returned=crop,display_rect_as_returned=rect,effective_rotation_as_returned=rotation,coordinate_convention='MuPDF high-level page boxes; separate from PDF coordinates',font_count=len(rows),fonts=rows,embedding_is_metadata_declaration_only=True,document_text_API_calls=0))
