import unittest,json,copy
from src.statistics.snapshot_replay import restore,selected_paragraphs
from src.statistics.matched_prediction import BoundaryPredictor,examples,evaluate
class SnapshotTests(unittest.TestCase):
 def setUp(self):
  self.train=examples([[list(w) for w in ['ab','bc','ca','ab']],[list(w) for w in ['ac','ca','ab','bc']]])
  self.original=BoundaryPredictor(self.train);self.snap=self.original.snapshot()
 def test_exact_predictions_known_unknown_unseen(self):
  m=restore(self.snap)
  for e in self.train+[dict(y='z',x='z',c=(1,1,0)),dict(y='a',x='z',c=(2,2,0))]:self.assertEqual(m.predict(e),self.original.predict(e))
 def test_full_normalization(self):
  m=restore(self.snap)
  for c,x in [((2,2,0),'a'),((1,1,1),'z')]:
   for name in ['U','CTX','EDGE']:self.assertAlmostEqual(sum(m.probabilities(i,c,x)[name] for i in range(m.A)),1)
 def test_bad_global_margin_rejected(self):
  s=copy.deepcopy(self.snap);s['outcome_counts'][1]+=1
  with self.assertRaises(ValueError):restore(s)
 def test_duplicate_sparse_id_rejected(self):
  s=copy.deepcopy(self.snap);s['controls'][0]['outcomes'].append(s['controls'][0]['outcomes'][0])
  with self.assertRaises(ValueError):restore(s)
 def test_context_edge_margin_rejected(self):
  s=copy.deepcopy(self.snap);s['edges'][0]['c'][2]=(s['edges'][0]['c'][2]+1)%3
  with self.assertRaises(ValueError):restore(s)
 def test_source_filter_precedes_parse(self):
  target={'tag':'p','book_path':'book2','inclusive_text':'fixture'}
  lines=[b'{"tag": "p", "book_path": "closed", malformed}',json.dumps(target).encode(),b'{"tag": "head", "book_path": "book2", malformed}']
  self.assertEqual(list(selected_paragraphs(lines,'book2')),[target])
 def test_compact_source_json(self):
  target={'tag':'p','book_path':'book2','inclusive_text':'fixture'}
  self.assertEqual(list(selected_paragraphs([json.dumps(target,separators=(',',':')).encode()],'book2')),[target])
 def test_selected_malformed_not_silently_dropped(self):
  with self.assertRaises(json.JSONDecodeError):list(selected_paragraphs([b'{"tag": "p", "book_path": "book2", malformed}'],'book2'))
if __name__=='__main__':unittest.main()