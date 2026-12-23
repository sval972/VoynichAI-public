import unittest
from src.corpus.pdf_paint_state import PaintState,classify_nonpaint,font_glyph_page_box,transform_box,intersect
class Tests(unittest.TestCase):
    def test_default_possibly_painted(self):self.assertEqual(classify_nonpaint(PaintState().state),'POSSIBLY_PAINTED_OR_UNQUALIFIED')
    def test_white_not_proof(self):
        p=PaintState();p.step(b'g',[1]);self.assertEqual(classify_nonpaint(p.state),'POSSIBLY_PAINTED_OR_UNQUALIFIED')
    def test_invisible_mode(self):
        p=PaintState();p.step(b'Tr',[3]);self.assertEqual(classify_nonpaint(p.state),'CERTIFIED_NONPAINTING_TEXT_MODE')
    def test_clip_only_mode(self):
        p=PaintState();p.step(b'Tr',[7]);self.assertEqual(classify_nonpaint(p.state),'CERTIFIED_NONPAINTING_TEXT_MODE')
    def test_zero_fill(self):
        p=PaintState();p.extgstate({'/ca':0});self.assertEqual(classify_nonpaint(p.state),'CERTIFIED_ZERO_PAINT_OPACITY')
    def test_fill_stroke_both_required(self):
        p=PaintState();p.step(b'Tr',[2]);p.extgstate({'/ca':0});self.assertEqual(classify_nonpaint(p.state),'POSSIBLY_PAINTED_OR_UNQUALIFIED');p.extgstate({'/CA':0});self.assertEqual(classify_nonpaint(p.state),'CERTIFIED_ZERO_PAINT_OPACITY')
    def test_softmask_withholds_opacity_proof(self):
        p=PaintState();p.extgstate({'/ca':0,'/SMask':'UNKNOWN'});self.assertEqual(classify_nonpaint(p.state),'POSSIBLY_PAINTED_OR_UNQUALIFIED')
    def test_q_restore(self):
        p=PaintState();p.step(b'q',[]);p.step(b'Tr',[3]);p.step(b'Q',[]);self.assertEqual(p.state['text_render_mode'],0)
    def test_rectangle_clip(self):
        p=PaintState();p.step(b're',[10,10,20,20]);p.step(b'W*',[]);p.step(b'n',[]);self.assertEqual(p.state['clip_enclosing_box'],[10,10,30,30])
    def test_unknown_path_keeps_enclosure(self):
        p=PaintState();p.step(b'm',[10,10]);p.step(b'W',[]);p.step(b'n',[]);self.assertEqual(p.state['clip_enclosing_box'],[0,0,612,792])
    def test_bound_outside(self):self.assertEqual(classify_nonpaint(PaintState().state,[-20,1,-10,2],True),'CERTIFIED_GLYPH_OUTSIDE_ENCLOSING_CLIP')
    def test_origin_outside_but_outline_overlaps(self):self.assertEqual(classify_nonpaint(PaintState().state,[-20,1,10,2],True),'POSSIBLY_PAINTED_OR_UNQUALIFIED')
    def test_unqualified_bound_not_proof(self):self.assertEqual(classify_nonpaint(PaintState().state,[-20,1,-10,2],False),'POSSIBLY_PAINTED_OR_UNQUALIFIED')
    def test_affine_box(self):self.assertEqual(transform_box([0,0,2,3],[0,1,-1,0,10,20]),[7,20,10,22])
    def test_font_size_scale_rise(self):
        p=PaintState();p.step(b'Tf',['/F',10]);p.step(b'Tz',[50]);p.step(b'Ts',[2]);self.assertEqual(font_glyph_page_box([0,0,1000,1000],1000,p.state,[1,0,0,1,20,30]),[20,32,25,42])
    def test_touching_boundary(self):self.assertEqual(classify_nonpaint(PaintState().state,[-10,1,0,2],True),'CERTIFIED_GLYPH_OUTSIDE_ENCLOSING_CLIP')
    def test_empty_clip(self):
        p=PaintState();p.step(b'W',[]);p.step(b'n',[]);self.assertEqual(classify_nonpaint(p.state,[1,1,2,2],True),'CERTIFIED_GLYPH_OUTSIDE_ENCLOSING_CLIP')
    def test_unknown_extfont(self):
        p=PaintState();p.extgstate({'/Font':'UNKNOWN'});self.assertEqual(classify_nonpaint(p.state,[-20,1,-10,2],True),'POSSIBLY_PAINTED_OR_UNQUALIFIED')
    def test_stroke_extent_not_bounded_by_outline(self):
        p=PaintState();p.step(b'Tr',[2]);self.assertEqual(classify_nonpaint(p.state,[-20,1,-10,2],True),'POSSIBLY_PAINTED_OR_UNQUALIFIED')
if __name__=='__main__':unittest.main()
