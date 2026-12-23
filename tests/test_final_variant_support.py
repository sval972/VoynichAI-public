import itertools,unittest
from src.corpus.atomic_units import UnitMap
from src.statistics.final_variant_support import support,summarize,transform,extract,CELLS

def event(i,base='a',folio='f1',role='interior',end='r',paragraph='unmarked_unknown'):
 return dict(id=str(i),base=base,folio_group=folio,fold=int(folio[1:])%5,line_role=role,ending=end,token=base+end,paragraph_role=paragraph,comparison_eligible=bool(base) and role in ('interior','last'),standalone_compatible=True,exclusions=[])
def mapping(composite=False):
 text='##BIT STA1 Eva-\n#=~\n<(comment)>\n#(comment)\nA1 a\nR1 r\nM1 m\n'
 return UnitMap(text+('X1 ar\n' if composite else ''))
class SupportTests(unittest.TestCase):
 def test_exact_bounds_by_binary_enumeration(self):
  for ni in range(4):
   for nl in range(4):
    for nm in range(ni+nl+1):
     possibilities=set()
     for chosen in itertools.combinations(range(ni+nl),nm):possibilities.add(sum(i>=ni for i in chosen))
     x=min(possibilities);c=dict(interior_r=ni-(nm-x),interior_m=nm-x,last_r=nl-x,last_m=x);s=support(c)
     self.assertEqual(set(range(s['last_m_min'],s['last_m_max']+1)),possibilities)
     self.assertEqual(s['variable'],len(possibilities)>1)
 def test_separation_is_variable(self):
  s=support(dict(interior_r=5,interior_m=0,last_r=0,last_m=5))
  self.assertTrue(s['variable']);self.assertFalse(s['all_four_positive']);self.assertEqual(s['feasible_tables'],6)
 def test_fixed_margins(self):
  for c in [dict(interior_r=4,interior_m=0,last_r=3,last_m=0),dict(interior_r=4,interior_m=3,last_r=0,last_m=0)]:self.assertFalse(support(c)['variable'])
 def test_between_folio_is_not_within_folio(self):
  e=[event(1),event(2,folio='f2',role='last',end='m')]
  a,_=summarize(e,'ALL_EVA','BASE');b,ss=summarize(e,'ALL_EVA','BASE_FOLIO')
  self.assertEqual(a['variable_occurrences'],2);self.assertEqual(b['variable_occurrences'],0);self.assertEqual(len(ss),2)
 def test_paragraph_unknown_and_separation(self):
  e=[event(1),event(2,role='last',end='m',paragraph='marked_end')]
  a,_=summarize(e,'ALL_EVA','BASE');b,_=summarize(e,'ALL_EVA','BASE_PARAGRAPH')
  self.assertEqual(a['variable_occurrences'],2);self.assertEqual(b['variable_occurrences'],0)
 def test_all_four_cells(self):
  e=[event(i,role=role,end=end) for i,(role,end) in enumerate(itertools.product(('interior','last'),('r','m')))]
  z,ss=summarize(e,'ALL_EVA','BASE');self.assertEqual(z['all_four_positive_strata'],1);self.assertEqual(ss[0]['feasible_tables'],3)
 def test_exact_gate_and_concentration(self):
  e=[]
  for i in range(50):
   for role,end in [('interior','r'),('last','m')]:e.append(event(len(e),base='b'+str(i%10),folio='f'+str(i//5),role=role,end=end))
  a,_=summarize(e,'ALL_EVA','BASE_FOLIO');self.assertTrue(a['ready']);self.assertEqual(a['variable_occurrences'],100)
  b,_=summarize(e[:-1],'ALL_EVA','BASE_FOLIO');self.assertFalse(b['gates']['occurrences_100'])
  for row in e:row['base']='same';row['token']='same'+row['ending']
  c,_=summarize(e,'ALL_EVA','BASE_FOLIO');self.assertFalse(c['gates']['bases_5']);self.assertFalse(c['gates']['max_base_half'])
 def test_unit_compatibility(self):
  self.assertTrue(transform('a',mapping())['standalone_compatible'])
  x=transform('a',mapping(True));self.assertFalse(x['standalone_compatible']);self.assertEqual(x['variants']['r']['terminal_spelling'],'ar')
 def test_candidate_exclusions_and_preservation(self):
  mp=mapping();tokens=['ar','m','am'];con=[mp.encode(t) for t in tokens]
  row=dict(view='ZL|strict-v1',locus_id='fake',folio_group='f1',split='train',paragraph_end=False,tokens=tokens,units=[v[0] for v in con],spans=[v[1] for v in con])
  events,t=extract([row],{'ZL':mp},{'f1':0});self.assertEqual(len(events),3)
  self.assertEqual([e['comparison_eligible'] for e in events],[False,False,True]);self.assertEqual(events[1]['exclusions'],['empty_base']);self.assertEqual(events[0]['exclusions'],['first_or_only_position'])
  row['split']='test'
  with self.assertRaises(ValueError):extract([row],{'ZL':mp},{'f1':0})
 def test_empty_panel_and_bad_counts(self):
  z,s=summarize([],'ALL_EVA','BASE');self.assertFalse(z['ready']);self.assertIsNone(z['variable_fraction_panel'])
  with self.assertRaises(ValueError):support(dict(interior_r=-1,interior_m=0,last_r=0,last_m=1))
if __name__=='__main__':unittest.main()
