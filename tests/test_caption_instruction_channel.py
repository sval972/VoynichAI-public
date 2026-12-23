import unittest,copy
from src.corpus.caption_instruction_channel import operation_channel,observe_cell
def op(text='A',color=['GRAY',[0]],index=0,**extra):
    s=dict(text_render_mode=0,fill_alpha=1,transparency_qualified=True,blend='Normal',softmask='None',fill=color);s.update(extra);return dict(operation_index=index,paint_state=s,original_operator=dict(pieces=[dict(kind='STRING',font_decoded_label=text)]))
class Tests(unittest.TestCase):
    def test_black(self):self.assertEqual(operation_channel(op()),'BLACK_FILL_INSTRUCTION')
    def test_white(self):self.assertEqual(operation_channel(op(color=['GRAY',[1]])),'WHITE_FILL_INSTRUCTION')
    def test_rgb_black(self):self.assertEqual(operation_channel(op(color=['RGB',[0,0,0]])),'BLACK_FILL_INSTRUCTION')
    def test_rgb_white(self):self.assertEqual(operation_channel(op(color=['RGB',[1,1,1]])),'WHITE_FILL_INSTRUCTION')
    def test_gray_unknown(self):self.assertEqual(operation_channel(op(color=['GRAY',[.1]])),'OTHER_OR_UNQUALIFIED')
    def test_no_threshold(self):self.assertEqual(operation_channel(op(color=['GRAY',[.999999]])),'OTHER_OR_UNQUALIFIED')
    def test_alpha_unknown(self):self.assertEqual(operation_channel(op(fill_alpha=.9999)),'OTHER_OR_UNQUALIFIED')
    def test_invisible_not_black(self):self.assertEqual(operation_channel(op(text_render_mode=3)),'OTHER_OR_UNQUALIFIED')
    def test_stroked_unknown(self):self.assertEqual(operation_channel(op(text_render_mode=2)),'OTHER_OR_UNQUALIFIED')
    def test_softmask_unknown(self):self.assertEqual(operation_channel(op(softmask='MASK')),'OTHER_OR_UNQUALIFIED')
    def test_blend_unknown(self):self.assertEqual(operation_channel(op(blend='Multiply')),'OTHER_OR_UNQUALIFIED')
    def test_missing_decode_unknown(self):self.assertEqual(operation_channel(op(None)),'OTHER_OR_UNQUALIFIED')
    def test_white_preserved_strict_fails(self):
        x=observe_cell([op('Ä'),op('|',['GRAY',[1]],1)],'Ä');self.assertFalse(x['strict_all_text_matches']);self.assertTrue(x['black_caption_matches']);self.assertEqual(x['white_instruction_text'],'|');self.assertEqual(x['all_extracted_text'],'Ä|')
    def test_unknown_censors_even_matching_black(self):self.assertFalse(observe_cell([op('A'),op('|',['RGB',[1,0,0]],1)],'A')['black_caption_matches'])
    def test_order_not_sorted(self):self.assertEqual(observe_cell([op('B',index=9),op('A',index=1)],'BA')['black_instruction_text'],'BA')
    def test_header_not_value(self):self.assertFalse(observe_cell([op('Header')],None)['black_caption_matches'])
    def test_cmyk_not_converted(self):self.assertEqual(operation_channel(op(color=['CMYK',[0,0,0,1]])),'OTHER_OR_UNQUALIFIED')
    def test_input_immutable(self):
        records=[op('A')];old=copy.deepcopy(records);observe_cell(records,'A');self.assertEqual(records,old)
if __name__=='__main__':unittest.main()
