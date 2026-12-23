import unittest
from src.corpus.conllu_surface_preserving import parse_document


def row(id,form,misc='_',feat='_'):
    return '\t'.join([str(id),form,'lemma','X','_',feat,'_','_','_',misc])+'\n'


class ParserTests(unittest.TestCase):
    def block(self,text):return next(b for b in parse_document(text)['blocks'] if b['status']!='SEPARATOR')
    def test_basic(self):self.assertEqual(self.block(row(1,'a')+row(2,'b'))['reconstructed_FORM_text'],'a b')
    def test_mwt_no_double_count(self):
        b=self.block(row('1-2','ab')+row(1,'a')+row(2,'b')+row(3,'c'));self.assertEqual(b['reconstructed_FORM_text'],'ab c');self.assertEqual(len(b['records']),4)
    def test_empty_fields_preserved(self):self.assertEqual(self.block(row(1,'a',feat=''))['records'][0]['fields'][5],'')
    def test_no_unicode_normalization(self):self.assertEqual(self.block(row(1,'e\u0301'))['reconstructed_FORM_text'],'e\u0301')
    def test_empty_node_not_surface(self):self.assertEqual(self.block(row(1,'a')+row('1.1','x')+row(2,'b'))['reconstructed_FORM_text'],'a b')
    def test_empty_node_wrong_parent(self):self.assertEqual(parse_document(row(1,'a')+row('2.1','x'))['status'],'PARTIAL_SCHEMA_REFUSAL')
    def test_missing_empty_index(self):self.assertEqual(parse_document(row(1,'a')+row('1.2','x'))['status'],'PARTIAL_SCHEMA_REFUSAL')
    def test_no_missing_ids(self):self.assertEqual(parse_document(row(1,'a')+row(3,'c'))['status'],'PARTIAL_SCHEMA_REFUSAL')
    def test_no_duplicate_ids(self):self.assertEqual(parse_document(row(1,'a')+row(1,'b'))['status'],'PARTIAL_SCHEMA_REFUSAL')
    def test_missing_child(self):self.assertEqual(parse_document(row('1-3','abc')+row(1,'a')+row(2,'b'))['status'],'PARTIAL_SCHEMA_REFUSAL')
    def test_overlapping_ranges(self):self.assertEqual(parse_document(row('1-2','ab')+row('2-3','bc')+row(1,'a')+row(2,'b')+row(3,'c'))['status'],'PARTIAL_SCHEMA_REFUSAL')
    def test_mwt_after_child(self):self.assertEqual(parse_document(row(1,'a')+row('1-2','ab')+row(2,'b'))['status'],'PARTIAL_SCHEMA_REFUSAL')
    def test_nine_fields(self):self.assertEqual(parse_document('1\ta\t_\t_\t_\t_\t_\t_\t_\n')['status'],'PARTIAL_SCHEMA_REFUSAL')
    def test_eleven_fields(self):self.assertEqual(parse_document(row(1,'a').rstrip('\n')+'\t_\n')['status'],'PARTIAL_SCHEMA_REFUSAL')
    def test_unknown_form(self):self.assertEqual(parse_document(row(1,'_'))['status'],'PARTIAL_SCHEMA_REFUSAL')
    def test_spaceafter(self):self.assertEqual(self.block(row(1,'a','SpaceAfter=No')+row(2,',','SpaceAfter=No')+row(3,'b'))['reconstructed_FORM_text'],'a,b')
    def test_unsupported_spaceafter(self):self.assertEqual(parse_document(row(1,'a','SpaceAfter=Yes'))['status'],'PARTIAL_SCHEMA_REFUSAL')
    def test_duplicate_spaceafter(self):self.assertEqual(parse_document(row(1,'a','SpaceAfter=No|SpaceAfter=No'))['status'],'PARTIAL_SCHEMA_REFUSAL')
    def test_child_spacing_not_outer_spacing(self):self.assertEqual(self.block(row('1-2','ab')+row(1,'a')+row(2,'b','SpaceAfter=No')+row(3,'c'))['reconstructed_FORM_text'],'ab c')
    def test_text_layer_difference_not_repaired(self):self.assertEqual(self.block('# text = ab\n'+row(1,'a')+row(2,'b'))['comment_vs_reconstruction'],'SOURCE_LAYER_DIFFERENCE')
    def test_multiple_text_comments_refused(self):self.assertEqual(parse_document('# text = a\n# text = a\n'+row(1,'a'))['status'],'PARTIAL_SCHEMA_REFUSAL')
    def test_header_only_retained(self):self.assertEqual(parse_document('## text: sample\n')['status'],'NO_USABLE_TEXT')
    def test_raw_newlines_roundtrip(self):
        text='# text = a\r\n'+row(1,'a').replace('\n','\r\n')+'\r\n';r=parse_document(text);self.assertEqual(''.join(s for b in r['blocks'] for s in b['raw_lines']),text)
    def test_bad_block_does_not_vanish(self):
        r=parse_document(row(1,'a')+'\n'+row(3,'c'));self.assertEqual(r['accepted_blocks'],1);self.assertEqual(r['refused_blocks'],1)
    def test_unicode_separator_is_literal_form(self):self.assertEqual(self.block(row(1,'a\u2028b'))['reconstructed_FORM_text'],'a\u2028b')
