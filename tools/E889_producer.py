from pathlib import Path
from tools import E889_io as io
from src.corpus.retained_transfer import retain_stream
def execute(reg):
 source=Path(reg['font_source']['path']);target=io.local(reg['raw_copy']);value=dict(source_before=None,source_after=None,copy=None,copy_path=reg['raw_copy'],diagnostic=None,ready=False,no_font_parse_or_glyphs=True)
 try:
  before=source.stat();value['source_before']={**io.identity(source,reg['source_byte_cap']),'mtime_ns':before.st_mtime_ns};expected={k:reg['font_source'][k] for k in ['bytes','SHA256']};assert {k:value['source_before'][k] for k in expected}==expected
  with source.open('rb') as stream:value['copy']=retain_stream(stream,target,byte_cap=reg['source_byte_cap'],expected_length=expected['bytes'])
  after=source.stat();value['source_after']={**io.identity(source,reg['source_byte_cap']),'mtime_ns':after.st_mtime_ns};s=value['copy'];value['ready']=bool(value['source_before']==value['source_after'] and s['complete']is True and s['eof_seen']is True and s['termination']=='eof' and s['declared_length_matches']is True and s['exception']is None and s['retained_bytes']==expected['bytes'] and s['sha256']==expected['SHA256'])
 except (OSError,ValueError,AssertionError,TypeError):value['diagnostic']='FIXED_SOURCE_OR_EXCLUSIVE_COPY_REFUSED'
 return value
