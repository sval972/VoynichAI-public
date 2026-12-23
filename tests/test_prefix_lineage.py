import unittest
from src.statistics.prefix_lineage import parse

def fixture(mode='emitted'):
 budget=7 if mode in ('space','trim_loss') else 55
 rows=[f'L\t1\t0\t0\t{budget}\tfalse\tfalse','S\t1\t1\t0\ttrue\tfalse\tcho\t','B\t1\t1\t1\tcho\t','R\t1\t1\t1\t1\tchedy','H\t1\t1\t1\t1\tchedy','F\t1\t1\t1\t1\tchedy','G\t1\t1\t1\ttrue\tfalse\tfalse',f'W\t1\t1\t1\t0\tchedy\t{budget}\t0','D\t1\t1\t1\t0\tchedy',f'A\t1\t1\t1\t0\tchedy\t0\t{budget-5}']
 source='kar' if mode=='ineligible' else 'ol';first=source[0];rows.extend([f'S\t1\t2\t0\ttrue\tfalse\t{source}\tchedy',f'B\t1\t2\t2\t{source}\tchedy','C\t1\t2\t2\t0\t2\t40',f'P\t1\t2\t2\t1\t0\tq\t{source}\t{first}\t2\t40\ttrue'])
 word='qol'
 if mode=='ineligible':
  rows.extend(['C\t1\t2\t2\t1\t2\t20','P\t1\t2\t2\t2\t1\to\tkar\tk\t2\t20\tfalse','Y\t1\t2\t2\t2\tokar']);word='okar'
 else:rows.append('Y\t1\t2\t2\t1\tqol')
 rows.extend([f'R\t1\t2\t2\t1\t{word}',f'H\t1\t2\t2\t1\t{word}',f'F\t1\t2\t2\t{2 if mode=="secondary" else 1}\t{word+(",ol" if mode=="secondary" else "")}',f'G\t1\t2\t2\t{"false" if mode=="group" else "true"}\tfalse\tfalse'])
 text='chedy';n=1
 if mode!='group':
  after='ol' if mode=='trim_loss' else word;rows.extend([f'W\t1\t2\t2\t0\t{word}\t{budget-5}\t1',f'D\t1\t2\t2\t0\t{after}'])
  if mode=='space':rows.append('X\t1\t2\t2\t0\tqol\t2')
  else:
   text+=' '+after;n+=1;rows.append(f'A\t1\t2\t2\t0\t{after}\t1\t{budget-len(text)}')
  if mode=='secondary':
   rows.extend([f'W\t1\t2\t2\t1\tol\t{budget-len(text)}\t2','D\t1\t2\t2\t1\tol']);text+=' ol';n+=1;rows.append(f'A\t1\t2\t2\t1\tol\t2\t{budget-len(text)}')
 rows.append(f'E\t1\t2\t2\t{n}\t{text}');return '\n'.join(rows)+'\n'
class PrefixTests(unittest.TestCase):
 def test_emitted(self):
  lines,details,s=parse(fixture());self.assertEqual(s['primary_emitted'],1);self.assertEqual(details[0]['status'],'primary_emitted');self.assertEqual(lines[0]['text'],'chedy qol')
 def test_ineligible_not_later_word(self):
  lines,d,s=parse(fixture('ineligible'));self.assertEqual(d[0]['status'],'prefix_ineligible');self.assertIsNone(d[0]['primary']);self.assertEqual(lines[0]['text'],'chedy okar')
 def test_group_rejection(self):self.assertEqual(parse(fixture('group'))[1][0]['status'],'group_rejected')
 def test_space_rejection(self):self.assertEqual(parse(fixture('space'))[1][0]['status'],'primary_space_rejected')
 def test_trim_loses_q(self):
  s=parse(fixture('trim_loss'))[2];self.assertEqual(s['primary_emitted'],1);self.assertEqual(s['primary_q_start'],0);self.assertEqual(s['primary_trim_changed'],1)
 def test_secondary(self):
  s=parse(fixture('secondary'))[2];self.assertEqual(s['secondary_emitted'],1);self.assertEqual(s['secondary_q_start'],0)
 def test_tampered_draw(self):
  with self.assertRaises(AssertionError):parse(fixture().replace('2\t40\ttrue','2\t99\ttrue'))
 def test_missing_success(self):
  with self.assertRaises(AssertionError):parse(fixture().replace('Y\t1\t2\t2\t1\tqol\n',''))
 def test_missing_emission(self):
  with self.assertRaises(AssertionError):parse(fixture().replace('A\t1\t2\t2\t0\tqol\t1\t46\n',''))
 def test_duplicate_id(self):
  with self.assertRaises(AssertionError):parse(fixture('ineligible').replace('P\t1\t2\t2\t2\t1','P\t1\t2\t2\t1\t1'))
 def test_incomplete_line(self):
  with self.assertRaises(AssertionError):parse(fixture().rsplit('E\t',1)[0])
 def test_gallows_prefix_loss(self):
  text=fixture().replace('H\t1\t2\t2\t1\tqol','H\t1\t2\t2\t1\tol').replace('F\t1\t2\t2\t1\tqol','F\t1\t2\t2\t1\tol').replace('W\t1\t2\t2\t0\tqol','W\t1\t2\t2\t0\tol').replace('D\t1\t2\t2\t0\tqol','D\t1\t2\t2\t0\tol').replace('A\t1\t2\t2\t0\tqol\t1\t46','A\t1\t2\t2\t0\tol\t1\t47').replace('chedy qol\n','chedy ol\n');self.assertEqual(parse(text)[2]['primary_q_start'],0)
