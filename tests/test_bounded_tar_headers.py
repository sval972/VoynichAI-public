from pathlib import Path
from io import BytesIO
import unittest,tempfile,tarfile,gzip
from src.corpus.bounded_tar_headers import scan_headers,copy_exact_regular


class BoundedTarHeaderTests(unittest.TestCase):
    def setUp(self):
        root=Path('cache/E545_fixtures');root.mkdir(parents=True,exist_ok=True);self.tmp=tempfile.TemporaryDirectory(dir=root);self.root=Path(self.tmp.name)
    def tearDown(self):assert self.root.resolve().is_relative_to(Path.cwd().resolve());self.tmp.cleanup()
    def archive(self,rows):
        memory=BytesIO()
        with tarfile.open(fileobj=memory,mode='w',format=tarfile.USTAR_FORMAT) as archive:
            for name,kind,data in rows:
                info=tarfile.TarInfo(name);info.mtime=0
                if kind=='DIRECTORY':info.type=tarfile.DIRTYPE;info.size=0;archive.addfile(info)
                elif kind=='SYMLINK':info.type=tarfile.SYMTYPE;info.linkname='elsewhere';archive.addfile(info)
                else:info.size=len(data);archive.addfile(info,BytesIO(data))
        path=self.root/'source.tar.gz';path.write_bytes(gzip.compress(memory.getvalue(),mtime=0));return path
    def test_headers_only(self):
        r=scan_headers(self.archive([('images','DIRECTORY',b''),('images/a','REGULAR',b'abc')]));self.assertEqual(r['status'],'COMPLETE_SAFE_HEADER_INVENTORY');self.assertEqual(r['declared_regular_bytes'],3);self.assertFalse((self.root/'images').exists())
    def test_traversal(self):self.assertEqual(scan_headers(self.archive([('../escape','REGULAR',b'x')]))['status'],'REFUSED_UNSAFE_OR_UNSUPPORTED_MEMBER')
    def test_symlink(self):self.assertEqual(scan_headers(self.archive([('link','SYMLINK',b'')]))['status'],'REFUSED_UNSAFE_OR_UNSUPPORTED_MEMBER')
    def test_duplicate(self):self.assertEqual(scan_headers(self.archive([('a','REGULAR',b'x'),('./a','REGULAR',b'y')]))['status'],'REFUSED_DUPLICATE_PATH')
    def test_member_bound(self):self.assertEqual(scan_headers(self.archive([('a','REGULAR',b'12345')]),max_member_bytes=4)['status'],'REFUSED_UNSAFE_OR_UNSUPPORTED_MEMBER')
    def test_total_bound(self):self.assertEqual(scan_headers(self.archive([('a','REGULAR',b'1234'),('b','REGULAR',b'1234')]),max_total_bytes=7)['status'],'REFUSED_DECLARED_TOTAL_BOUND')
    def test_count_bound(self):self.assertEqual(scan_headers(self.archive([('a','REGULAR',b'x'),('b','REGULAR',b'y')]),max_members=1)['status'],'REFUSED_MEMBER_COUNT_BOUND')
    def test_corrupt(self):
        path=self.root/'bad.gz';path.write_bytes(b'invalid');self.assertEqual(scan_headers(path)['status'],'REFUSED_ARCHIVE_PARSE')
    def test_exact_copy(self):
        path=self.archive([('not_selected','REGULAR',b'other'),('chosen','REGULAR',b'abc')]);headers=scan_headers(path)['headers'];target=self.root/'chosen.partial';r=copy_exact_regular(path,headers[1],target);self.assertEqual(target.read_bytes(),b'abc');self.assertEqual(r['bytes'],3)
    def test_absent_not_basename(self):
        path=self.archive([('dir/a','REGULAR',b'x')])
        with self.assertRaises(ValueError):copy_exact_regular(path,dict(name='a',kind='REGULAR',size=1),self.root/'absent')
    def test_size_mismatch(self):
        path=self.archive([('a','REGULAR',b'xx')])
        with self.assertRaises(ValueError):copy_exact_regular(path,dict(name='a',kind='REGULAR',size=1),self.root/'bad')
    def test_preserve_target(self):
        path=self.archive([('a','REGULAR',b'x')]);target=self.root/'old';target.write_bytes(b'old')
        with self.assertRaises(AssertionError):copy_exact_regular(path,dict(name='a',kind='REGULAR',size=1),target)
        self.assertEqual(target.read_bytes(),b'old')


if __name__=='__main__':unittest.main()
