import unittest,io,time
from tools.E464_capped_metadata import resource_allowed,copy_body
class MetadataTransferTests(unittest.TestCase):
    def test_resource(self):
        u='https://example.org/index.html';self.assertTrue(resource_allowed(u,u));self.assertFalse(resource_allowed(u,'http://example.org/index.html'));self.assertFalse(resource_allowed(u,u+'?new=1'));self.assertFalse(resource_allowed(u,'https://elsewhere.org/index.html'))
    def test_exact_cap(self):
        out=io.BytesIO();self.assertEqual(copy_body(io.BytesIO(b'1234'),out,4,time.monotonic()+2),4);self.assertEqual(out.getvalue(),b'1234')
    def test_partial_preserved(self):
        out=io.BytesIO()
        with self.assertRaises(ValueError):copy_body(io.BytesIO(b'12345'),out,4,time.monotonic()+2)
        self.assertEqual(out.getvalue(),b'12345')
    def test_expired_no_read(self):
        out=io.BytesIO()
        with self.assertRaises(TimeoutError):copy_body(io.BytesIO(b'1234'),out,4,time.monotonic()-1)
        self.assertEqual(out.getvalue(),b'')
if __name__=='__main__':unittest.main()
