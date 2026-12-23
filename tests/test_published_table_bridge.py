import unittest
from src.corpus.published_table_bridge import join_supplied_tables as f
def glyph(font=25,code='61'):return dict(font_object=[font,0],encoded_hex=code,source_reference=dict(page=3,operation=1))
def pair(code='unit',gs=None,uncertain=False):return dict(pair_id='p',code_label=code,glyph_candidates=[glyph()] if gs is None else gs,uncertified_label_or_glyph=uncertain)
def row(values=['A'],kind='LETTER_OR_CHUNK',gs=None,verified=True):return dict(row=1,label_verified=verified,value=dict(kind=kind,alternatives=values),glyph_candidates=[glyph()] if gs is None else gs)
class Tests(unittest.TestCase):
    def test_exact(self):self.assertEqual(f([pair()],[row()])['entries'][0]['status'],'RECONSTRUCTED_SUPPLIED_VALUES')
    def test_other_byte(self):self.assertEqual(f([pair(gs=[glyph(code='62')])],[row()])['entries'][0]['status'],'UNMAPPED_PUBLISHED_KEY_GLYPH')
    def test_other_font(self):self.assertEqual(f([pair(gs=[glyph(84)])],[row()])['entries'][0]['status'],'UNMAPPED_PUBLISHED_KEY_GLYPH')
    def test_code_collision(self):self.assertEqual(f([pair(),pair(gs=[glyph(84)])],[row()])['entries'][0]['status'],'AMBIGUOUS_CODE_GLYPH')
    def test_alternatives(self):self.assertEqual(len(f([pair()],[row(['A','Ä'])])['entries'][0]['supplied_values']),2)
    def test_opcode(self):self.assertEqual(f([pair()],[row(['REPEAT_PREVIOUS_CONSONANT'],'CONTEXT_OPERATOR')])['entries'][0]['supplied_values'][0]['kind'],'CONTEXT_OPERATOR')
    def test_unverified_label(self):self.assertEqual(f([pair()],[row(verified=False)])['unqualified_key_rows'],[1])
    def test_multiglyph(self):self.assertEqual(f([pair(gs=[glyph(),glyph(code='62')])],[row()])['entries'][0]['status'],'INCOMPLETE_OR_UNCERTIFIED_CELL')
    def test_empty(self):self.assertEqual(f([pair(code='',gs=[])],[row()])['entries'][0]['status'],'EMPTY_TABLE_PAIR')
    def test_uncertain(self):self.assertEqual(f([pair(uncertain=True)],[row()])['entries'][0]['status'],'INCOMPLETE_OR_UNCERTIFIED_CELL')
    def test_multiple_glyph_key_row(self):self.assertEqual(f([pair()],[row(gs=[glyph(),glyph(code='62')])])['entries'][0]['status'],'RECONSTRUCTED_SUPPLIED_VALUES')
    def test_all_cells_retained(self):self.assertEqual(len(f([pair(),pair(code='',gs=[])],[row()])['entries']),2)
if __name__=='__main__':unittest.main()
