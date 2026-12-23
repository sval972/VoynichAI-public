from pathlib import Path
from http.client import IncompleteRead
from io import BytesIO
from unittest.mock import patch
import unittest
from src.corpus.retained_transfer import retain_stream,ROOT

class Partial:
    def read(self,n):raise IncompleteRead(b'xyz',10)
class Error:
    def read(self,n):raise ConnectionError('constructed read failure')
class BrokenWrite:
    def __enter__(self):return self
    def __exit__(self,*args):return False
    def write(self,block):raise OSError('constructed disk write failure')

class TestRetainedTransfer(unittest.TestCase):
    def setUp(self):
        folder=ROOT/'cache/OP004_fixture_tests';folder.mkdir(parents=True,exist_ok=True)
        self.path=folder/(self._testMethodName+'.bin');self.assertFalse(self.path.exists())
    def tearDown(self):
        if self.path.exists():self.path.unlink()
    def test_eof(self):
        r=retain_stream(BytesIO(b'abcdef'),self.path,100,2,6)
        self.assertTrue(r['complete']);self.assertEqual(self.path.read_bytes(),b'abcdef')
    def test_empty_eof(self):self.assertTrue(retain_stream(BytesIO(b''),self.path,10)['complete'])
    def test_partial_exception(self):
        r=retain_stream(Partial(),self.path,10)
        self.assertFalse(r['complete']);self.assertEqual(self.path.read_bytes(),b'xyz')
        self.assertEqual(r['exception']['partial_unretained_bytes'],0)
    def test_partial_cap_explicit(self):
        r=retain_stream(Partial(),self.path,2)
        self.assertEqual(self.path.read_bytes(),b'xy');self.assertEqual(r['exception']['partial_unretained_bytes'],1)
    def test_read_error(self):self.assertEqual(retain_stream(Error(),self.path,10)['termination'],'read_error')
    def test_length_mismatch(self):self.assertEqual(retain_stream(BytesIO(b'a'),self.path,10,2,2)['termination'],'length_mismatch')
    def test_cap_incomplete(self):self.assertFalse(retain_stream(BytesIO(b'ab'),self.path,2,2,2)['complete'])
    def test_existing_destination_refused(self):
        self.path.write_bytes(b'preserved')
        with self.assertRaises(FileExistsError):retain_stream(BytesIO(b'new'),self.path,10)
        self.assertEqual(self.path.read_bytes(),b'preserved')
    def test_invalid_cap(self):
        with self.assertRaises(ValueError):retain_stream(BytesIO(),self.path,0)
    def test_invalid_chunk(self):
        with self.assertRaises(ValueError):retain_stream(BytesIO(),self.path,10,False)
    def test_invalid_length(self):
        with self.assertRaises(ValueError):retain_stream(BytesIO(),self.path,10,1,-1)
    def test_disk_write_not_network_error(self):
        with patch.object(Path,'open',return_value=BrokenWrite()):
            with self.assertRaisesRegex(OSError,'disk write'):retain_stream(BytesIO(b'abc'),self.path,10)

if __name__=='__main__':unittest.main()
