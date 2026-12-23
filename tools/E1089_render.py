"""Two fixed full-source-viewport renderers; no text/OCR API or source mutation."""
import os,subprocess,hashlib,math
from pathlib import Path
from PIL import Image
from tools import E1089_io as io
from tools.E1010_process_tree_v2 import stop_tree
def raster_profile(path,s):
    assert path.is_file()and path.stat().st_size<=s['PNG_byte_cap'];raw=path.read_bytes();assert raw.startswith(b'\x89PNG\r\n\x1a\n')
    from tools.E1089_png_A import png
    from tools.E1089_png_B import pngscan
    structural=png(raw);assert structural==pngscan(raw)and structural['dimensions'][0]*structural['dimensions'][1]<=s['PNG_area_cap']
    with Image.open(path)as im:
        assert im.format=='PNG'and im.mode=='RGB'and getattr(im,'n_frames',1)==1 and 'transparency'not in im.info and 0<im.width<=s['PNG_dimension_cap']and 0<im.height<=s['PNG_dimension_cap']and im.width*im.height<=s['PNG_area_cap'];im.load();pixels=im.tobytes();assert len(pixels)==im.width*im.height*3<=s['RGB_byte_cap'];dimensions=[im.width,im.height]
    assert structural['dimensions']==dimensions
    return dict(path=path.relative_to(io.R).as_posix(),bytes=len(raw),SHA256=hashlib.sha256(raw).hexdigest(),dimensions=dimensions,mode='RGB',RGB_bytes=len(pixels),RGB_SHA256=hashlib.sha256(pixels).hexdigest(),original_renderer_PNG_preserved=True)
def render(role,source,out,count,s):
    assert role in ['POPPLER','MUPDF']and count>=2 and not out.exists();before=io.digest(source);out.parent.mkdir(parents=True,exist_ok=True);terminal=None
    if role=='POPPLER':
        prefix=out.with_suffix('');command=[s['Poppler_executable'],'-f','2','-l','2','-r',str(s['DPI']),'-cropbox','-hide-annotations','-singlefile','-png',str(source),str(prefix)];timeout=False;cleanup=None
        with out.with_suffix('.stdout.bin').open('xb')as o,out.with_suffix('.stderr.bin').open('xb')as e:
            p=subprocess.Popen(command,cwd=io.R,env=io.env(),stdout=o,stderr=e,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            try:code=p.wait(timeout=s['Poppler_child_seconds'])
            except subprocess.TimeoutExpired:timeout=True;cleanup=stop_tree(p,out.with_suffix('.cleanup'));code=p.wait(timeout=2)
        terminal=out.with_suffix('.terminal.json');io.write(terminal.relative_to(io.R).as_posix(),dict(command=command,parent_pid=os.getpid(),child_pid=p.pid,returncode=code,child_ended=p.poll()is not None,timeout=timeout,cleanup=cleanup));assert code==0 and not timeout and out.is_file()
    else:
        import pymupdf
        with pymupdf.open(source)as doc:
            assert doc.is_pdf and not doc.is_repaired and not doc.is_encrypted and not doc.needs_pass and doc.xref_get_key(-1,'Encrypt')[0]=='null'and doc.page_count==count;page=doc[1];rect=page.rect;assert rect.width>0 and rect.height>0 and all(math.isfinite(x)for x in rect);pix=page.get_pixmap(matrix=pymupdf.Matrix(s['DPI']/72,s['DPI']/72),colorspace=pymupdf.csRGB,alpha=False,annots=False);assert pix.width<=s['PNG_dimension_cap']and pix.height<=s['PNG_dimension_cap']and pix.width*pix.height<=s['PNG_area_cap']and pix.n==3;pix.save(out)
    assert io.digest(source)==before;value=raster_profile(out,s);value.update(renderer=role,source_SHA256=before,physical_PDF_page=2,DPI=s['DPI'],viewport='FULL_SOURCE_DECLARED_CROPBOX_OR_MEDIABOX_DEFAULT',intrinsic_rotation_retained=True,annotations_rendered=False,text_or_OCR_APIs_called=False,renderer_terminal=None if terminal is None else terminal.relative_to(io.R).as_posix(),independent_physical_glyph_truth=False);return value
