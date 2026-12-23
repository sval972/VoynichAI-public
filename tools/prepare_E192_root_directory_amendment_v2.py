from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
p=Path('data/raw/E192_seedling_archive/udhr_unicode_pre2016.tar');h=p.read_bytes()[:512];name=h[:100].split(b'\0',1)[0];kind=h[156:157];size=int(h[124:136].rstrip(b'\0 ').lstrip(b' ') or b'0',8)
assert name==b'/' and kind==b'5' and size==0
out=Path('logs/research_continuation_to_5pct/E192_first_raw_header_v1.json');assert not out.exists();dump(out,dict(raw_name_hex=name.hex(),type_hex=kind.hex(),size=size,header_sha256=__import__('hashlib').sha256(h).hexdigest(),source_sha256=sha(p),empty_directory_only=True,payload_text_decoded=False))
p=Path('src/corpus/quarantined_tar_headers_v2.py');assert not p.exists();s=Path('src/corpus/quarantined_tar_headers.py').read_text(encoding='utf-8-sig');s=s.replace('"""Bounded tar header/payload-hash inspection; no extraction or text decoding."""','"""Registered v2: permit only a zero-size single-slash root directory; no extraction."""');s=s.replace("  if not name or PurePosixPath(name).is_absolute()", "  kind=header[156:157];size=_number(header[124:136])\n  root_directory_only=name=='/' and kind==b'5' and size==0\n  if not name or (PurePosixPath(name).is_absolute() and not root_directory_only)");p.write_text(s,encoding='utf-8')
p=Path('tests/test_quarantined_tar_headers_v2.py');assert not p.exists();s=Path('tests/test_quarantined_tar_headers.py').read_text(encoding='utf-8-sig').replace('from src.corpus.quarantined_tar_headers import','from src.corpus.quarantined_tar_headers_v2 import');s=s.replace("if __name__=='__main__':unittest.main()",''' def test_empty_root_directory_only(self):
  data=archive([('/',b'',tarfile.DIRTYPE),('a',b'x',tarfile.REGTYPE)]);r=inspect_tar(data);self.assertEqual(r[0]['raw_name'],'/');self.assertEqual(r[0]['name'],'');self.assertEqual(r[0]['type'],'directory');self.assertEqual(r[0]['size'],0)
  with tarfile.open(fileobj=io.BytesIO(data),mode='r:') as t:self.assertEqual([z['name'] for z in r],[z.name for z in t.getmembers()])
 def test_other_absolute_directories_refused(self):
  for name in ('/a','//a','../a'):
   with self.assertRaises(ValueError):inspect_tar(archive([(name,b'',tarfile.DIRTYPE)]))
 def test_empty_regular_refused(self):
  for value in (b'',b'x'):
   with self.assertRaises(ValueError):inspect_tar(archive([('',value,tarfile.REGTYPE)]))
if __name__=='__main__':unittest.main()''');p.write_text(s,encoding='utf-8')
p=Path('tools/run_E192_seedling_archive_headers_v2.py');assert not p.exists();s=Path('tools/run_E192_seedling_archive_headers.py').read_text(encoding='utf-8-sig').replace('from src.corpus.quarantined_tar_headers import','from src.corpus.quarantined_tar_headers_v2 import');i=s.index("O=Path('results/E192/v1')");j=s.index('try:members=inspect_tar(body)');prefix=s[:i]+'''O=Path('results/E192/v2');r=load('data/metadata/E192_header_amendment_v2.json');assert not (O/'member_inventory.json').exists()
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
assert sha(r['protocol'])==r['sha256'];raw=Path('data/raw/E192_seedling_archive/udhr_unicode_pre2016.tar');body=raw.read_bytes();original=load('data/metadata/E192_preregistration.json');acq=load('results/E192/v1/acquisition.json');gitsha=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\\0'+body).hexdigest()
assert acq['status']==200 and len(body)==5457920 and gitsha==original['expected_git_blob_SHA1']==acq['Git_blob_SHA1'] and sha(raw)==acq['sha256']
''';p.write_text(prefix+s[j:],encoding='utf-8')
p=Path('tools/verify_E192_seedling_archive_headers_v2.py');assert not p.exists();s=Path('tools/verify_E192_seedling_archive_headers.py').read_text(encoding='utf-8-sig').replace("O=Path('results/E192/v1')", "O=Path('results/E192/v2')").replace("r=load('data/metadata/E192_preregistration.json')","r=load('data/metadata/E192_header_amendment_v2.json')").replace("'tests.test_quarantined_tar_headers'", "'tests.test_quarantined_tar_headers_v2'").replace("'Ran 12 tests'", "'Ran 15 tests'").replace("acq=load(O/'acquisition.json')", "acq=load('results/E192/v1/acquisition.json')").replace("fixture_tests=12", "fixture_tests=15");p.write_text(s,encoding='utf-8')
print(dict(status='prepared_v2_only',new_fixtures=15,first_raw_header='empty_root_directory'))
