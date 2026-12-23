from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime,timezone
import sys,json,unittest,io
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings

class FolderLabels(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.rows=[]
    def handle_starttag(self,tag,attrs):
        values=[v for k,v in attrs if k=='aria-label']
        if len(values)==1 and isinstance(values[0],str) and values[0].endswith(' Shared folder'):self.rows.append(dict(tag=tag,aria_label=values[0],source_start_tag=self.get_starttag_text()))

class Checks(unittest.TestCase):
    def test_folder(self):
        p=FolderLabels();p.feed('<div aria-label="A Shared folder"></div>');self.assertEqual([r['aria_label'] for r in p.rows],['A Shared folder'])
    def test_nonfolder_and_script(self):
        p=FolderLabels();p.feed('<div aria-label="file.jpg"></div><script>var a=\'<div aria-label="Fake Shared folder">\';</script>');self.assertEqual(p.rows,[])
    def test_entity(self):
        p=FolderLabels();p.feed('<div aria-label="A &amp; B Shared folder"></div>');self.assertEqual(p.rows[0]['aria_label'],'A & B Shared folder');self.assertIn('&amp;',p.rows[0]['source_start_tag'])
    def test_duplicate_attribute_not_resolved(self):
        p=FolderLabels();p.feed('<div aria-label="A Shared folder" aria-label="B Shared folder"></div>');self.assertEqual(p.rows,[])

verify_bindings(load('data/metadata/LR061_summary_recovery_binding.json')['bindings']);out=Path('results/LR061');assert out.is_dir();target=out/'saved_metadata_observations.json';assert not target.exists();buffer=io.StringIO();result=unittest.TextTestRunner(stream=buffer).run(unittest.defaultTestLoader.loadTestsFromTestCase(Checks));(out/'metadata_parser_selftests.txt').write_text(buffer.getvalue(),encoding='utf8');assert result.wasSuccessful() and result.testsRun==4;requests=load(out/'ordinary_metadata_request_summary.json')['requests'];by_id={r['identity']:r for r in requests};penn=by_id['penn_linkset'];drive=by_id['author_linked_MSI_folder'];assert sha(penn['raw_path'])==penn['sha256'] and sha(drive['raw_path'])==drive['sha256'];linkset=json.loads(Path(penn['raw_path']).read_text(encoding='utf8'));items=[dict(anchor=entry.get('anchor'),**item) for entry in linkset['linkset'] for item in entry.get('item',[])];parser=FolderLabels();parser.feed(Path(drive['raw_path']).read_text(encoding='utf8'));parser.close();dump(target,dict(recorded_utc=datetime.now(timezone.utc).isoformat(),institutional_linkset_items=items,only_observed_items_not_global_release_inventory=True,author_linked_directory_folder_labels=parser.rows,folder_label_count=len(parser.rows),folder_labels_are_metadata_not_verified_child_file_payloads=True,original_author_annotation_dump_admitted=False,global_nonavailability_not_established=True,alternative_MSI_source_lead=True,MSI_payload_images_or_native_annotations_downloaded=False,metadata_parser_fixtures=4));print(dict(linkset_items=items,folder_labels=[r['aria_label'] for r in parser.rows],no_new_network_or_native_payload=True),flush=True)
