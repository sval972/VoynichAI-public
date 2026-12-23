import unittest
from tools.E400_acquisition_v2 import allowed
class Tests(unittest.TestCase):
    def test_exact_registered_pypi_metadata_route(self):
        self.assertTrue(allowed('https://pypi.org/pypi/pyarrow/20.0.0/json'))
        self.assertFalse(allowed('https://pypi.org/pypi/other/json'))
        self.assertFalse(allowed('https://pypi.org/pypi/pyarrow/20.0.0/json?other=1'))
if __name__=='__main__':unittest.main()
