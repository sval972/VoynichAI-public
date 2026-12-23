import unittest
import numpy as np
from PIL import Image
from src.imaging.fixed_contact_sheet import make_sheet

class Cases(unittest.TestCase):
    def test_coordinate_pixels(self):
        core=Image.fromarray(np.arange(18,dtype=np.uint8).reshape(2,3,3));context=Image.fromarray(np.arange(60,dtype=np.uint8).reshape(4,5,3));sheet,rows=make_sheet([dict(annotation_id='1',core=core,context=context)]);p=rows[0];sp=sheet.load();cp=core.load();xp=context.load()
        for y in range(4):
            for x in range(5):self.assertEqual(sp[x,y+24],xp[x,y])
        for y in range(8):
            for x in range(12):self.assertEqual(sp[p['display_box'][0]+x,24+y],cp[x//4,y//4])
    def test_multiple_rows(self):
        entries=[dict(annotation_id=str(i),core=Image.new('RGB',(2,3),(i,2,3)),context=Image.new('RGB',(5,7))) for i in range(5)];sheet,p=make_sheet(entries);self.assertEqual(sheet.height,5*36);self.assertEqual([v['row_y'] for v in p],[0,36,72,108,144])
    def test_refused_context(self):
        sheet,p=make_sheet([dict(annotation_id='1',core=Image.new('RGB',(2,3)),context=None)]);self.assertIsNone(p[0]['context_box'])
    def test_empty(self):
        with self.assertRaises(ValueError):make_sheet([])
    def test_limit(self):
        with self.assertRaises(ValueError):make_sheet([{}]*6)
    def test_mode(self):
        with self.assertRaises(ValueError):make_sheet([dict(annotation_id='1',core=Image.new('L',(2,3)))])

if __name__=='__main__':unittest.main()
