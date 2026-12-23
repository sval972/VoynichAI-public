import unittest
from src.corpus.source_boundary_windows import make_pool
class SourceWindowsTests(unittest.TestCase):
 def para(self,values,id='p'):
  return dict(usage='fit',language='LA',group='3',paragraph_id=id,spans=[dict(kind='word',eligible=x is not None,target=x or '',token_id=id+'|'+str(i),hyphen_adjacent=False) for i,x in enumerate(values)])
 def test_window_tail(self):
  p,c,g,r=make_pool([self.para(list('abcdef'))],'LA');self.assertEqual(p[0]['content'],list('abcd'));self.assertEqual((c['used_words'],c['discarded_tail_words']),(4,2));self.assertEqual(p[0]['token_ids'],['p|0','p|1','p|2','p|3'])
 def test_break(self):
  p,c,g,r=make_pool([self.para(['a','b',None,'c','d','e','f'])],'LA');self.assertEqual(p[0]['content'],list('cdef'));self.assertEqual(c['ineligible_breaks'],1);self.assertEqual(c['discarded_tail_words'],2)
 def test_paragraph_reset(self):
  p,c,g,r=make_pool([self.para(list('abc'),'p'),self.para(list('def'),'q')],'LA');self.assertEqual(p,[]);self.assertEqual(c['discarded_tail_words'],6)
 def test_delimiter_hyphen(self):
  p=self.para(list('abcd'));p['spans'][0]['hyphen_adjacent']=True;p['spans'].insert(2,dict(kind='delimiter',surface='-\n.'));w,c,_,_=make_pool([p],'LA');self.assertEqual(w[0]['content'],list('abcd'));self.assertEqual(c['hyphen_adjacent_eligible_words'],1)
 def test_gate(self):
  p=self.para(['a']);p['usage']='evaluation'
  with self.assertRaises(ValueError):make_pool([p],'LA')
 def test_empty_invalid(self):
  self.assertEqual(make_pool([],'LA')[0],[]);p=self.para(['a']);p['spans'][0]['target']=''
  with self.assertRaises(ValueError):make_pool([p],'LA')
if __name__=='__main__':unittest.main()
