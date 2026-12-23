import unittest,copy
from tools.E440_institutional_selection import select,LABEL,IMAGE,SERVICE
def source():
    return {'canvases':[{'index':157,'width':7925,'height':7268,'canvas_id':'https://collections.library.yale.edu/manifests/oid/2002046/canvas/1006231','label':{'none':[LABEL]},'images':[{'id':IMAGE,'width':7925,'height':7268,'format':'image/jpeg','service':[{'@id':SERVICE}]}]}]}
class SelectionTests(unittest.TestCase):
    def test_exact(self):self.assertEqual(select(source(),{'f85_f86':{'split':'train'}})['expected_size'],[7925,7268])
    def test_reject_nontraining_group(self):
        for role in ['val','test',None]:
            with self.assertRaises(ValueError):select(source(),{'f85_f86':{'split':role}})
    def test_reject_missing_and_duplicate(self):
        for inv in [{'canvases':[]},{'canvases':source()['canvases']*2}]:
            with self.assertRaises(ValueError):select(inv,{'f85_f86':{'split':'train'}})
    def test_reject_near_label(self):
        d=source();d['canvases'][0]['label']['none']=['85r (part) 86v (part) (part of 85-86 foldout)']
        with self.assertRaises(ValueError):select(d,{'f85_f86':{'split':'train'}})
    def test_reject_identity_and_dimension_changes(self):
        for field,value in [('width',2412),('canvas_id','wrong'),('index',155)]:
            d=source();d['canvases'][0][field]=value
            with self.assertRaises(ValueError):select(d,{'f85_f86':{'split':'train'}})
    def test_reject_wrong_service_image_and_multi_image(self):
        for kind in ['service','image','multiple']:
            d=source();c=d['canvases'][0]
            if kind=='service':c['images'][0]['service'][0]['@id']='wrong'
            elif kind=='image':c['images'][0]['id']='wrong'
            else:c['images']*=2
            with self.assertRaises(ValueError):select(d,{'f85_f86':{'split':'train'}})
if __name__=='__main__':unittest.main()
