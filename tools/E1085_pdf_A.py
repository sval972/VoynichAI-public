"""Strict pypdf container and complete page geometry inventory; zero text APIs."""
import math
def inspect(path,s):
    from pypdf import PdfReader,__version__
    raw=path.read_bytes();assert len(raw)<=s['body_cap']and raw.startswith(b'%PDF-')and b'%%EOF'in raw[-1024:]
    rows=[]
    with path.open('rb')as source:
        reader=PdfReader(source,strict=True);assert not reader.is_encrypted;count=len(reader.pages);assert type(count)is int and 1<=count<=s['page_count_cap']
        for i,page in enumerate(reader.pages):
            box=page.mediabox;coords=[float(box.left),float(box.bottom),float(box.right),float(box.top)];assert all(math.isfinite(x)and abs(x)<=s['coordinate_abs_cap']for x in coords)and coords[0]<coords[2]and coords[1]<coords[3]
            present='/Rotate'in page;rotation=page.get('/Rotate')
            if present:assert type(rotation)is not bool and isinstance(rotation,(int,float))and math.isfinite(rotation)and -3600<=rotation<=3600 and rotation%90==0
            else:assert rotation is None
            rows.append(dict(physical_PDF_page=i+1,media_box_as_returned=coords,rotation_as_returned=rotation,rotation_present_in_parsed_page=present))
    return dict(common=dict(format='PDF',page_count=count,encrypted=False),private=dict(engine='pypdf',engine_version=__version__,strict_reader=True,coordinate_convention='pypdf MediaBox left/bottom/right/top; no transform',pages=rows,text_or_metadata_strings_extracted=0,image_render_or_attachment_APIs_called=False,internal_parser_activity='NOT_TRACED'))
