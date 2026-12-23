from pathlib import Path
source=Path('tests/test_copy_projection_and_gate.py').read_text(encoding='utf8');target=Path('tests/test_copy_projection_and_gate_v2.py');assert not target.exists();source=source.replace('from src.corpus.copy_text_projection import decode_field,project_copy','from src.corpus.copy_text_projection import decode_field\nfrom src.corpus.copy_text_projection_v2 import project_copy')
extra='''    def test_quoted_irrelevant_header_poison(self):
        payload=b'COPY digipal_allograph (id, "default") FROM stdin;\\n1\\t\\xff\\n\\\\.\\nCOPY digipal_image (id) FROM stdin;\\n2\\n\\\\.\\n'
        self.assertEqual(project_copy(BytesIO(payload),'digipal_image',['id'])['rows'][0]['fields'],dict(id='2'))
    def test_quoted_target_still_refused(self):
        with self.assertRaises(ValueError):project_copy(BytesIO(b'COPY digipal_image ("id") FROM stdin;\\n1\\n\\\\.\\n'),'digipal_image',['id'])
    def test_unsupported_other_format_still_refused(self):
        with self.assertRaises(ValueError):project_copy(BytesIO(b'COPY other (id) FROM stdin WITH CSV;\\n1\\n\\\\.\\n'),'digipal_image',['id'])

'''
source=source.replace("if __name__=='__main__':unittest.main()",extra+"if __name__=='__main__':unittest.main()");target.write_text(source,encoding='utf8')
for kind in ['run','verify']:
 original=Path(f'tools/{kind}_E527_gate.py');dest=Path(f'tools/{kind}_E527_gate_v2.py');assert not dest.exists();text=original.read_text(encoding='utf8').replace("E527_preregistration.json","E527_preregistration_v2.json").replace("results/E527/v1","results/E527/v2").replace("tests.test_copy_projection_and_gate'","tests.test_copy_projection_and_gate_v2'").replace("Ran 14 tests","Ran 17 tests").replace('from src.corpus.copy_text_projection import project_copy','from src.corpus.copy_text_projection_v2 import project_copy').replace('E527_output_binding_v1.json','E527_output_binding_v2.json')
 if kind=='verify':
  text+='\nfrom src.corpus.copy_text_projection import HEADER\ndiag=load("results/E527/v1/unsupported_header_diagnostic.json");assert HEADER.fullmatch(diag["header_ASCII"].encode("ascii")) is None\n'
 dest.write_text(text,encoding='utf8')
