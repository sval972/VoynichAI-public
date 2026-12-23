import unittest,copy
from src.corpus.published_table_bridge import join_supplied_tables
from src.corpus.supplied_alias_extension import extend_unmapped
def glyph(font=25,code='61'):return dict(font_object=[font,0],encoded_hex=code,source_reference=dict(page=3,operation=1))
def pair(gs=None,label='new'):return dict(pair_id=label,code_label=label,glyph_candidates=[glyph()] if gs is None else gs,uncertified_label_or_glyph=False)
def row(verified=True):return dict(row=1,label_verified=verified,value=dict(kind='LETTER_OR_CHUNK',alternatives=['U']),glyph_candidates=[glyph(84,'0020')])
def inputs():
    a=glyph();b=glyph(84,'0020');canonical=dict(commands=[['moveTo',[[[0,1],[0,1]]]]],advance=[1,2],left_side_bearing=[0,1],pdf_width=[500,1],nonempty=True);units=[dict(**g,mapping=dict(status='QUALIFIED'),canonical=copy.deepcopy(canonical)) for g in [a,b]];proof=dict(a=dict(font_object=a['font_object'],encoded_hex=a['encoded_hex']),b=dict(font_object=b['font_object'],encoded_hex=b['encoded_hex']),status='QUALIFIED_IDENTICAL_PROGRAM_OUTLINE_METRICS');return units,[proof]
class Tests(unittest.TestCase):
    def go(self,pairs=None,rows=None,units=None,proofs=None):
        u,p=inputs();pairs=[pair()] if pairs is None else pairs;rows=[row()] if rows is None else rows;base=join_supplied_tables(pairs,rows);return base,extend_unmapped(base,rows,p if proofs is None else proofs,u if units is None else units)
    def test_direct(self):self.assertEqual(self.go()[1]['entries'][0]['supplied_values'][0]['value'],'U')
    def test_reverse(self):
        u,p=inputs();p[0]['a'],p[0]['b']=p[0]['b'],p[0]['a'];self.assertEqual(self.go(units=u,proofs=p)[1]['changed_source_pair_ids'],['new'])
    def test_unverified_label_stays_unknown(self):self.assertEqual(self.go(rows=[row(False)])[1]['changed_source_pair_ids'],[])
    def test_other_encoded_byte(self):self.assertEqual(self.go(pairs=[pair([glyph(code='62')])])[1]['changed_source_pair_ids'],[])
    def test_other_font(self):self.assertEqual(self.go(pairs=[pair([glyph(26)])])[1]['changed_source_pair_ids'],[])
    def test_existing_entry_unchanged(self):
        base,new=self.go(pairs=[pair([glyph(84,'0020')])]);self.assertEqual(base['entries'],new['entries'])
    def test_empty_outline_rejected(self):
        u,p=inputs();u[0]['canonical']['nonempty']=False
        with self.assertRaises(ValueError):self.go(units=u,proofs=p)
    def test_unequal_width_rejected(self):
        u,p=inputs();u[0]['canonical']['pdf_width']=[501,1]
        with self.assertRaises(ValueError):self.go(units=u,proofs=p)
    def test_unqualified_proof_rejected(self):
        u,p=inputs();p[0]['status']='OUTLINE_MISMATCH'
        with self.assertRaises(ValueError):self.go(units=u,proofs=p)
    def test_source_pair_unchanged(self):
        base,new=self.go();self.assertEqual(base['entries'][0]['source_pair'],new['entries'][0]['source_pair']);self.assertEqual(base['entries'][0]['supplied_values'],[])
    def test_no_implicit_transitive_alias(self):self.assertEqual(self.go(pairs=[pair([glyph(85,'0020')])])[1]['changed_source_pair_ids'],[])
    def test_unmatched_bookkeeping(self):self.assertEqual(self.go()[1]['unmatched_key_glyphs'],[])
if __name__=='__main__':unittest.main()
