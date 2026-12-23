import unittest
from copy import deepcopy
from src.corpus.copiale_format import format_index
from src.corpus.copiale_event_alignment import header_sidecar,align_events
C='CIPHER_INPUT_DEVELOPMENT';A='TRUTH_ONLY_DEVELOPMENT'
def d(text,role=C):return format_index(text.encode('utf8'),role)
class Tests(unittest.TestCase):
    def test_unseen_no_space_header(self):self.assertEqual(header_sidecar(d('##PAGE 765\nx'))['headers'][0]['page_id'],'765')
    def test_indentation(self):self.assertTrue(header_sidecar(d(' \t##PAGE 7'))['lines'][0]['header_grammar_extension_applied'])
    def test_old_header(self):self.assertFalse(header_sidecar(d('## PAGE 1'))['lines'][0]['header_grammar_extension_applied'])
    def test_unknown_header(self):self.assertEqual(header_sidecar(d('##PAGE x'))['unparsed_page_like_lines'],[0])
    def test_optional_spacing(self):self.assertEqual(header_sidecar(d('##\t\tPAGE 7'))['headers'][0]['page_id'],'7')
    def test_raw_fields_unchanged(self):
        doc=d('##PAGE 1\n x.  *tri*?');old=deepcopy(doc);header_sidecar(doc);self.assertEqual(old,doc)
    def test_blank_kept_but_not_compared(self):
        x=align_events(d('##PAGE 1\n\na\n'),d('## PAGE 1\nb',A));self.assertTrue(x['candidate_pairing_ready']);self.assertEqual(x['cipher_sidecar']['lines'][1]['new_line_kind'],'BLANK')
    def test_comment_mismatch(self):self.assertFalse(align_events(d('## note\n## PAGE 1\na'),d('## other\n## PAGE 1\nb',A))['exact_full_signature_agreement'])
    def test_body_count_no_shift(self):self.assertFalse(align_events(d('## PAGE 1\na\nb'),d('## PAGE 1\nx',A))['candidate_pairing_ready'])
    def test_id_mismatch(self):self.assertFalse(align_events(d('## PAGE 1\na'),d('## PAGE 2\nb',A))['exact_full_signature_agreement'])
    def test_duplicate_blocked(self):self.assertFalse(align_events(d('## PAGE 1\na\n## PAGE 1\nb'),d('## PAGE 1\nx\n## PAGE 1\ny',A))['candidate_pairing_ready'])
    def test_preheader_and_order_blocks(self):
        for s in ['a\n## PAGE 1\nb','## PAGE 2\na\n## PAGE 1\nb']:self.assertFalse(align_events(d(s),d(s,A))['candidate_pairing_ready'])
    def test_different_body_is_only_candidate(self):
        x=align_events(d('## PAGE 1\na'),d('## PAGE 1\ncompletely different',A));self.assertTrue(x['candidate_pairing_ready']);self.assertTrue(x['no_translation_word_join_or_decoded_key_assertion'])
    def test_catchword_role(self):self.assertEqual(align_events(d('## PAGE 1\n#a'),d('## PAGE 1\n#b',A))['candidate_pairs'][0]['pair_role'],'CATCHWORD_FORMAT_CORRESPONDENCE_CANDIDATE')
    def test_role_rejection(self):
        with self.assertRaises(ValueError):align_events(d('a',A),d('b',A))
    def test_censor_rejection(self):
        x=d('a');x['status']='CENSORED'
        with self.assertRaises(ValueError):header_sidecar(x)
if __name__=='__main__':unittest.main()
