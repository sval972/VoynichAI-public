import unittest,json,uuid
from pathlib import Path
from tools.research_checkpoint_helpers_scoped_v3 import local_path,verify_bindings,prior_manifest_links,ROOT
from tools.run_positional_inventory import sha
class Check(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder=ROOT/'cache/E371_scoped_seal_fixtures'/uuid.uuid4().hex;cls.folder.mkdir(parents=True);cls.file=cls.folder/'immutable_source.txt';cls.file.write_text('preserved source\n',encoding='utf-8');cls.rel=cls.file.relative_to(ROOT).as_posix()
    def test_inside(self):self.assertEqual(local_path(self.rel),self.file)
    def test_traversal(self):
        with self.assertRaises(ValueError):local_path('../outside_artifact')
    def test_absolute_inside(self):self.assertEqual(local_path(str(self.file)),self.file)
    def test_missing(self):
        with self.assertRaises(FileNotFoundError):verify_bindings({self.rel+'.missing':'0'*64})
    def test_tamper(self):
        with self.assertRaises(ValueError):verify_bindings({self.rel:'0'*64})
    def test_exact(self):self.assertEqual(verify_bindings({self.rel:sha(self.file)}),{self.rel:sha(self.file)})
    def test_prior_links(self):
        links=prior_manifest_links('E371');self.assertIn('results/E368/report_artifact_manifest.json',links);self.assertNotIn('results/E371/report_artifact_manifest.json',links);self.assertEqual(links['results/E368/report_artifact_manifest.json'],sha('results/E368/report_artifact_manifest.json'))
if __name__=='__main__':unittest.main()
