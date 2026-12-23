import unittest
from src.corpus.pdf_font_resources import inventory,resolve_font,FontState
class Ref:
    def __init__(self,i,obj,generation=0):self.idnum=i;self.generation=generation;self.obj=obj
    def get_object(self):return self.obj
def font(i=1,name='/Same'):return Ref(i,{'/BaseFont':name,'/Subtype':'/Type1'})
class Tests(unittest.TestCase):
    def test_direct(self):self.assertEqual(inventory({'/Font':{'/F':font()}})[0]['global_font_object'],[1,0])
    def test_nested_form(self):self.assertEqual(inventory({'/XObject':{'/X':Ref(2,{'/Subtype':'/Form','/Resources':{'/Font':{'/F':font()}}})}})[0]['resource_path'],['/X'])
    def test_font_name_collision(self):self.assertIsNone(resolve_font('/F',inventory({'/Font':{'/F':font()},'/XObject':{'/X':Ref(3,{'/Subtype':'/Form','/Resources':{'/Font':{'/F':font(2)}}})}}))['global_font_object'])
    def test_same_object_multiple_scopes(self):
        f=font();rows=inventory({'/Font':{'/F':f},'/XObject':{'/X':Ref(2,{'/Subtype':'/Form','/Resources':{'/Font':{'/F':f}}})}});self.assertEqual(resolve_font('/F',rows)['global_font_object'],[1,0])
    def test_different_resource_names(self):self.assertEqual(resolve_font('/Other',inventory({'/Font':{'/F':font(),'/Other':font()}}))['global_font_object'],[1,0])
    def test_unresolved_not_guessed(self):self.assertIsNone(resolve_font('/F',inventory({'/Font':{'/F':{'/BaseFont':'/Same'}}}))['global_font_object'])
    def test_generation_identity(self):self.assertIsNone(resolve_font('/F',[dict(resource_name='/F',global_font_object=[1,0]),dict(resource_name='/F',global_font_object=[1,1])])['global_font_object'])
    def test_image_not_font_scope(self):self.assertEqual(inventory({'/XObject':{'/I':Ref(2,{'/Subtype':'/Image'})}}),[])
    def test_cycle_rejected(self):
        obj={'/Subtype':'/Form','/Resources':{}};ref=Ref(2,obj);obj['/Resources']['/XObject']={'/X':ref}
        with self.assertRaises(ValueError):inventory({'/XObject':{'/X':ref}})
    def test_graphics_restore(self):
        s=FontState();s.before(b'Tf',['/F',10]);s.before(b'q',[]);s.before(b'Tf',['/G',11]);s.before(b'Q',[]);self.assertEqual((s.font,s.size),('/F',10))
    def test_form_restore(self):
        s=FontState();s.before(b'Tf',['/F',10]);s.before(b'Do',['/X']);s.before(b'Tf',['/G',11]);s.after(b'Do');self.assertEqual((s.font,s.size),('/F',10))
    def test_unbalanced_rejected(self):
        with self.assertRaises(ValueError):FontState().before(b'Q',[])
if __name__=='__main__':unittest.main()
