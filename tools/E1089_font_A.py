"""pypdf parsed font declarations and full source-defined page2 viewport; no text APIs."""
import math
STANDARD={'Helvetica','Helvetica-Bold','Helvetica-Oblique','Helvetica-BoldOblique','Times-Roman','Times-Bold','Times-Italic','Times-BoldItalic','Courier','Courier-Bold','Courier-Oblique','Courier-BoldOblique','Symbol'}
def obj(v):return v.get_object()if hasattr(v,'get_object')else v
def font_record(font,resource):
    from pypdf.generic import DictionaryObject,StreamObject
    f=obj(font);assert isinstance(f,DictionaryObject);sub=str(f.get('/Subtype',''));name=str(f['/BaseFont'])if'/BaseFont'in f else None;classification='UNSUPPORTED_FONT_PROFILE';programs=[];descriptor=f.get('/FontDescriptor');descendant=None;charprocs=False
    target=f
    if sub=='/Type0':
        children=obj(f.get('/DescendantFonts'));assert isinstance(children,list)and len(children)==1;target=obj(children[0]);assert isinstance(target,DictionaryObject);descriptor=target.get('/FontDescriptor');descendant=str(target.get('/Subtype',''));assert descendant in ['/CIDFontType0','/CIDFontType2']
    if descriptor is not None:
        d=obj(descriptor);assert isinstance(d,DictionaryObject)
        for key in ['/FontFile','/FontFile2','/FontFile3']:
            if key in d:programs.append(dict(key=key,stream_declared=isinstance(obj(d[key]),StreamObject)))
    if sub=='/Type3':
        v=obj(f.get('/CharProcs'));charprocs=isinstance(v,DictionaryObject)and len(v)>0
        if charprocs and not programs:classification='EMBEDDED_TYPE3_CHARPROCS_DECLARED'
    elif sub in ['/Type1','/MMType1','/TrueType','/Type0']:
        if len(programs)==1 and programs[0]['stream_declared']:classification='EMBEDDED_FONT_PROGRAM_DECLARED'
        elif not programs and sub in ['/Type1','/TrueType']and name is not None and name.startswith('/')and name[1:]in STANDARD:classification='STANDARD_FONT_SUBSTITUTE_DECLARED'
    return dict(resource_as_parsed=str(resource),subtype_as_parsed=sub,basefont_as_parsed=name,descendant_subtype_as_parsed=descendant,font_program_fields=programs,Type3_nonempty_CharProcs_declared=charprocs,classification=classification,raw_PDF_name_lexemes_not_claimed=True)
def inspect(path,count,s):
    from pypdf import PdfReader,__version__
    raw=path.read_bytes();assert raw.startswith(b'%PDF-')and b'%%EOF'in raw[-1024:]
    with path.open('rb')as stream:
        doc=PdfReader(stream,strict=True);assert not doc.is_encrypted and len(doc.pages)==count and count>=2;p=doc.pages[1];media=[float(x)for x in p.mediabox];crop=[float(x)for x in p.cropbox];rotation=p.get('/Rotate',0)
        assert len(media)==len(crop)==4 and all(math.isfinite(x)and abs(x)<=1e6 for x in media+crop)and media[0]<media[2]and media[1]<media[3]and media[0]<=crop[0]<crop[2]<=media[2]and media[1]<=crop[1]<crop[3]<=media[3]
        assert type(rotation)is not bool and isinstance(rotation,(int,float))and math.isfinite(rotation)and -3600<=rotation<=3600 and rotation%90==0
        resources=obj(p.get('/Resources',{}));assert isinstance(resources,dict);fonts=obj(resources.get('/Font',{}));assert isinstance(fonts,dict)and len(fonts)<=s['font_cap'];rows=[]
        for i,(key,font)in enumerate(fonts.items()):
            try:record=font_record(font,key)
            except Exception as e:record=dict(resource_as_parsed=str(key),classification='UNSUPPORTED_FONT_PROFILE',private_error_class=type(e).__name__,unresolved_metadata_preserved_as_unknown=True)
            rows.append(dict(index=i+1,**record))
    supported=all(v['classification']!='UNSUPPORTED_FONT_PROFILE'for v in rows)
    return dict(common=dict(format='PDF',page_count=count,physical_PDF_page=2,all_page2_fonts_supported=supported,source_viewport_supported=True),private=dict(engine='pypdf',version=__version__,strict=True,MediaBox_as_parsed=media,CropBox_as_parsed=crop,rotation_as_parsed=rotation,coordinate_convention='pypdf PDF box coordinates; parsed values',font_count=len(rows),fonts=rows,embedding_is_metadata_declaration_only=True,document_text_API_calls=0))
