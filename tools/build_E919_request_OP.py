from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E919_io import local
s=local('tools/E915_request.py').read_text(encoding='utf8').replace('E915','E919').replace("'Accept':'text/html'","'Accept':'application/pdf'")
s=s.replace("if response.headers.get_content_type()!='text/html':raise ValueError('MIME')", "if response.headers.get_content_type()not in ['application/pdf','application/octet-stream']:raise ValueError('MIME')")
s=s.replace("    if response.headers.get_content_charset()not in [None,'utf-8','UTF-8']:raise ValueError('declared charset')\n",'')
s=s.replace("    result.update(success=True,entity_bytes=total,stream_SHA256=h.hexdigest())", "    with dest.open('rb')as source:\n        if source.read(5)!=b'%PDF-':raise ValueError('PDF signature')\n    result.update(success=True,entity_bytes=total,stream_SHA256=h.hexdigest())")
ast.parse(s)
with local('tools/E919_request.py').open('xb')as f:f.write(s.encode('utf8'))
print('Exact E919 PDF capture entry created; no request executed.')
