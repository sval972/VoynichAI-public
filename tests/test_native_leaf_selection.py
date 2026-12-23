import unittest
from copy import deepcopy
from src.corpus.native_leaf_selection import select_leaf
def inputs():
    return dict(role='Lf',paired_single=True,folio_group='f88',page='f88r'),dict(canvases=[dict(index=0,canvas_id='c',label={'none':['88r']},width=2,height=3,images=[dict(id='https://collections.library.yale.edu/iiif/2/1/full/full/0/default.jpg',width=2,height=3,format='image/jpeg',type='Image')])]),{'f88':{'split':'train','pages':['f88r','f88v']}}
class NativeLeafSelectionTests(unittest.TestCase):
    def test_exact(self):
        c,m,s=inputs();self.assertEqual(select_leaf(c,m,s)['expected_dimensions'],[2,3])
    def test_protected(self):
        c,m,s=inputs();s['f88']['split']='test'
        with self.assertRaises(ValueError):select_leaf(c,m,s)
    def test_missing_no_other_leaf(self):
        c,m,s=inputs();m['canvases'][0]['label']={'none':['88v']}
        with self.assertRaises(ValueError):select_leaf(c,m,s)
    def test_duplicate_canvas(self):
        c,m,s=inputs();m['canvases']*=2
        with self.assertRaises(ValueError):select_leaf(c,m,s)
    def test_duplicate_image(self):
        c,m,s=inputs();m['canvases'][0]['images']*=2
        with self.assertRaises(ValueError):select_leaf(c,m,s)
    def test_dimension_mismatch(self):
        c,m,s=inputs();m['canvases'][0]['images'][0]['height']=4
        with self.assertRaises(ValueError):select_leaf(c,m,s)
    def test_route(self):
        c,m,s=inputs();m['canvases'][0]['images'][0]['id']=m['canvases'][0]['images'][0]['id'].replace('/full/full/','/full/100,/')
        with self.assertRaises(ValueError):select_leaf(c,m,s)
    def test_no_mutation(self):
        args=inputs();before=deepcopy(args);select_leaf(*args);self.assertEqual(args,before)
if __name__=='__main__':unittest.main()
