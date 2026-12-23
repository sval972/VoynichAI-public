from pathlib import Path
from io import BytesIO
from http.client import HTTPResponse,IncompleteRead
from urllib.error import HTTPError
from unittest.mock import patch
import unittest
from src.corpus.http_entity_retention import retain_http_entity,exception_graph,ROOT

class Socket:
    def __init__(self,data):self.data=data
    def makefile(self,mode):return BytesIO(self.data)
def response(body,chunked=True,length=None):
    headers=b'HTTP/1.1 200 OK\r\n'+(b'Transfer-Encoding: chunked\r\n' if chunked else ('Content-Length: '+str(length)+'\r\n').encode())+b'\r\n'
    r=HTTPResponse(Socket(headers+body));r.begin();return r

class TestHTTPEntityRetention(unittest.TestCase):
    def setUp(self):
        folder=ROOT/'cache/OP005_fixture_tests';folder.mkdir(parents=True,exist_ok=True)
        self.path=folder/(self._testMethodName+'.bin');self.graph=Path(str(self.path)+'.errors.json')
        self.assertFalse(self.path.exists());self.assertFalse(self.graph.exists())
    def tearDown(self):
        for p in (self.path,self.graph):
            if p.exists():p.unlink()
    def run_response(self,r,length=None):return retain_http_entity(r,self.path,byte_cap=64,expected_length=length)
    def test_clean_chunked(self):
        r=self.run_response(response(b'3\r\nabc\r\n0\r\n\r\n'));self.assertTrue(r['complete']);self.assertEqual(self.path.read_bytes(),b'abc')
    def test_truncated_payload_retained(self):
        r=self.run_response(response(b'3\r\nab'));self.assertFalse(r['complete']);self.assertEqual(self.path.read_bytes(),b'ab')
    def test_no_framing_CR_in_entity(self):
        r=self.run_response(response(b'3\r\nabc\r'));self.assertFalse(r['complete']);self.assertEqual(self.path.read_bytes(),b'abc')
        self.assertIn('0d',self.graph.read_text())
    def test_binary_CRLF_payload(self):
        self.run_response(response(b'4\r\n\r\n\x00x\r\n0\r\n\r\n'));self.assertEqual(self.path.read_bytes(),b'\r\n\x00x')
    def test_zero_chunk(self):self.assertTrue(self.run_response(response(b'0\r\n\r\n'))['complete'])
    def test_nonchunked_short(self):
        r=self.run_response(response(b'ab',False,3),3);self.assertEqual(r['termination'],'length_mismatch');self.assertEqual(self.path.read_bytes(),b'ab')
    def test_http_error_wrapper(self):
        base=response(b'0\r\n\r\n');wrapped=HTTPError('https://invalid',404,'constructed',{},base)
        self.assertTrue(self.run_response(wrapped)['complete'])
    def test_unknown_reader_rejected(self):
        with self.assertRaises(TypeError):self.run_response(BytesIO(b'abc'))
    def test_existing_body(self):
        self.path.write_bytes(b'old')
        with self.assertRaises(FileExistsError):self.run_response(response(b'0\r\n\r\n'))
        self.assertEqual(self.path.read_bytes(),b'old')
    def test_existing_graph(self):
        self.graph.write_text('old')
        with self.assertRaises(FileExistsError):self.run_response(response(b'0\r\n\r\n'))
        self.assertFalse(self.path.exists())
    def test_nested_cycle_fragments(self):
        a=IncompleteRead(b'AB',5);b=IncompleteRead(b'CD',7);b.__cause__=a;a.__context__=b
        g=exception_graph(b);self.assertEqual(len(g['nodes']),2)
        self.assertEqual([n['partial_hex'] for n in g['nodes']],['4344','4142'])
        self.assertEqual(g['nodes'][1]['links']['__context__'],0)
    def test_malformed_chunk(self):
        r=self.run_response(response(b'bad-hex\r\n'));self.assertFalse(r['complete']);self.assertEqual(self.path.read_bytes(),b'')
    def test_graph_write_failure_propagates(self):
        original=Path.open
        def fail(path,*args,**kwargs):
            if path==self.graph:raise OSError('constructed graph write failure')
            return original(path,*args,**kwargs)
        with patch.object(Path,'open',fail):
            with self.assertRaisesRegex(OSError,'graph write'):self.run_response(response(b'0\r\n\r\n'))

if __name__=='__main__':unittest.main()
