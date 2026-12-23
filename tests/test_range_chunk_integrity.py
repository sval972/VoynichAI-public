from pathlib import Path
import unittest,uuid,hashlib
from src.corpus.range_chunk_integrity import planned_ranges,validate_response,verify_chunk,assemble

class Tests(unittest.TestCase):
    def setUp(self):
        self.root=Path.cwd()/'cache/E532_integrity_fixtures'/str(uuid.uuid4());self.root.mkdir(parents=True,exist_ok=False);assert self.root.resolve().is_relative_to(Path.cwd().resolve())
    def records(self):
        data=[b'abc',b'de'];records=[];start=0
        for i,body in enumerate(data):
            path=self.root/f'chunk_{i}.bin';path.write_bytes(body);records.append(dict(start=start,end=start+len(body)-1,raw_path=str(path),sha256=hashlib.sha256(body).hexdigest()));start+=len(body)
        return records
    def test_ranges(self):self.assertEqual(planned_ranges(10,4),[(0,3),(4,7),(8,9)])
    def test_range_response(self):validate_response(206,{'Content-Range':'bytes 4-7/10','Content-Length':'4'},4,7,10)
    def test_ignored_or_changed_range(self):
        for status,headers in [(200,{}),(206,{'Content-Range':'bytes 0-3/10'}),(206,{'Content-Range':'bytes 4-7/11'}),(206,{'Content-Range':'bytes 4-7/10','Content-Encoding':'gzip'})]:
            with self.assertRaises(ValueError):validate_response(status,headers,4,7,10)
    def test_bad_header_length(self):
        with self.assertRaises(ValueError):validate_response(206,{'Content-Range':'bytes 4-7/10','Content-Length':'8'},4,7,10)
    def test_chunk(self):
        r=self.records()[0];self.assertEqual(verify_chunk(r['raw_path'],0,2),r['sha256'])
        with self.assertRaises(ValueError):verify_chunk(r['raw_path'],0,3)
        with self.assertRaises(ValueError):verify_chunk(r['raw_path'],0,2,'0'*64)
    def test_assembly(self):
        result=assemble(self.records(),self.root/'assembled.partial',5,hashlib.md5(b'abcde').hexdigest());self.assertEqual(result['sha256'],hashlib.sha256(b'abcde').hexdigest());self.assertEqual((self.root/'assembled.partial').read_bytes(),b'abcde')
    def test_bad_full_hash_preserved(self):
        target=self.root/'failed.partial'
        with self.assertRaises(ValueError):assemble(self.records(),target,5,'0'*32)
        self.assertEqual(target.read_bytes(),b'abcde')
    def test_bad_plan(self):
        rows=self.records();rows[1]['start']=4
        with self.assertRaises(ValueError):assemble(rows,self.root/'bad.partial',5,'0'*32)
        self.assertFalse((self.root/'bad.partial').exists())
    def test_no_overwrite(self):
        target=self.root/'existing.partial';target.write_bytes(b'keep')
        with self.assertRaises(FileExistsError):assemble(self.records(),target,5,'0'*32)
        self.assertEqual(target.read_bytes(),b'keep')
    def test_invalid_sizes(self):
        for total,size in [(0,1),(1,0),(True,2),(-1,4)]:
            with self.assertRaises(ValueError):planned_ranges(total,size)

if __name__=='__main__':unittest.main()
