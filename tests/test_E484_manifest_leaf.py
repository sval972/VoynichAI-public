import unittest,copy
from tools.E484_manifest_leaf import select_leaf
def v2():return {'@type':'sc:Manifest','sequences':[{'canvases':[{'@id':'c','label':'1r','width':10,'height':20,'images':[{'resource':{'@type':'dctypes:Image','@id':'https://example.org/x.jpg','width':10,'height':20}}]}]}]}
class TestLeaf(unittest.TestCase):
 def test_v2(self):self.assertEqual(select_leaf(v2(),'1r')['canvas_ordinal'],0)
 def test_v3(self):
  m={'type':'Manifest','items':[{'id':'c','label':{'en':['1r']},'width':10,'height':20,'items':[{'items':[{'motivation':'painting','body':{'type':'Image','id':'https://example.org/x.jpg','width':10,'height':20}}]}]}]}
  self.assertEqual(select_leaf(m,'1r')['version'],3)
 def test_duplicate(self):
  m=v2();m['sequences'][0]['canvases']*=2
  with self.assertRaises(ValueError):select_leaf(m,'1r')
 def test_missing(self):
  with self.assertRaises(ValueError):select_leaf(v2(),'1 r')
 def test_multiple(self):
  m=v2();m['sequences'][0]['canvases'][0]['images']*=2
  with self.assertRaises(ValueError):select_leaf(m,'1r')
 def test_dimensions(self):
  m=v2();m['sequences'][0]['canvases'][0]['width']=True
  with self.assertRaises(ValueError):select_leaf(m,'1r')
