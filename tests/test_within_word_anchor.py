import unittest,math
from fractions import Fraction as F
from src.statistics import within_word_anchor as u

def row(word,i=0,fold=0,group='OWNED'):
    return dict(line='aa '+word+' bb',source_index=i,locus=f'OWNED.{i}',group=group,page=group,fold=fold,K=3,glyphs=len(word)+4)

class AnchorTests(unittest.TestCase):
    def test_event_locations_roles_novelty(self):
        rr=[row('adccab',0,0),row('adccac',1,1),row('adccab',2,2)]
        a,w,v=u.events(rr);b,ww,vv=u.events(rr,True);self.assertEqual((a,w,v),(b,ww,vv))
        e=a[0];self.assertEqual((e['index'],e['onset'],e['recent'],e['local'],e['position']),(4,'a','d',['c','c'],['INTERIOR',4,1]));self.assertFalse(e['novel']);self.assertTrue(a[2]['novel'])
        self.assertEqual(len(w),9);self.assertEqual(sum(x['targets'] for x in w),6)
    def test_exact_models_and_normalization(self):
        ee=u.events([row('adccaa',0),row('bdccbb',1),row('adccab',2)])[0];a=u.Model(ee);b=u.Oracle(ee);self.assertEqual(a.snapshot(),b.snapshot())
        for e in ee:
            for k in u.KINDS:
                pp=[a.probability(k,e,y) for y in u.ALPHABET];self.assertEqual(sum(pp),1);self.assertTrue(all(x>0 for x in pp));self.assertEqual(pp,[b.probability(k,e,y) for y in u.ALPHABET])
        e=dict(ee[0],position=['LAST',6,2],local=['z','z'],onset='z',recent='x');self.assertEqual(a.probability('ONSET',e),a.probability('LOCAL',e));self.assertEqual(a.probability('RECENT',e),a.probability('LOCAL',e))
    def test_onset_and_recent_positive_controls(self):
        def ev(first,remote,y):return dict(position=['INTERIOR',4,0],local=['c','c'],onset=first,recent=remote,y=y)
        onset=[ev(f,'d',f) for f in ('a','b') for _ in range(100)];m=u.Model(onset)
        self.assertGreater(m.probability('ONSET',onset[0]),m.probability('RECENT',onset[0]))
        recent=[ev('a',r,r) for r in ('d','e') for _ in range(100)];m=u.Model(recent)
        self.assertGreater(m.probability('RECENT',recent[0]),m.probability('ONSET',recent[0]))
    def test_novel_partition_and_fit_separation(self):
        rr=[row('adccaa',i,i%5,'OWNED'+str(i)) for i in range(10)];ee,words,vocab=u.events(rr);pred,fits=u.predict(ee,words,vocab)
        self.assertEqual(len(pred),20)
        for f in fits:self.assertFalse(set(f['fit_groups'])&set(f['query_groups']))
        self.assertFalse(any(e['novel'] for e in ee))
    def test_support_bootstrap_weights_and_conjunction(self):
        ee=[dict(group='G'+str(i%20),novel=i<250,fold=i%5) for i in range(1000)];self.assertTrue(u.support(ee)['ready']);ee.pop();self.assertFalse(u.support(ee)['ready'])
        pp=[dict(group='a',novel=True,bits=dict(LOCAL=2.,ONSET=1.,RECENT=1.5)) for _ in range(3)]+[dict(group='b',novel=False,bits=dict(LOCAL=1.,ONSET=1.,RECENT=1.))]
        # Both groups have NOVEL support in this controlled bootstrap to avoid an all-zero draw.
        pp[-1]['novel']=True;s=u.summarize(pp,{'a','b'},13);o=u.summarize(pp,{'a','b'},13,True)
        self.assertEqual(s['indices'],o['indices']);self.assertEqual(s['masks']['ALL']['contrasts']['ONSET_over_LOCAL']['gain'],.75)
        self.assertEqual(s['masks']['ALL']['groups'][0]['events'],3)
        for mask in ('ALL','NOVEL'):
            for k in s['masks'][mask]['contrasts']:
                for x,y in zip(s['masks'][mask]['contrasts'][k]['draws'],o['masks'][mask]['contrasts'][k]['draws']):self.assertAlmostEqual(x,y,12)
        good=dict(masks={m:dict(contrasts={k:dict(passes=True) for k in ('a','b')}) for m in ('ALL','NOVEL')});self.assertEqual(u.decision(dict(a=good,b=good)),'UNSEEN_WORD_ANCHOR_CRITERION_MET');good['masks']['NOVEL']['contrasts']['b']['passes']=False;self.assertEqual(u.decision(dict(a=good,b=good)),'ANCHOR_CRITERION_NOT_MET')
    def test_frame_barriers_and_target_not_a_feature(self):
        rr=[];split={}
        for i in range(682):
            g='OWNED'+str(i%43);split[g]=dict(split='train',pages=[g+'r']);r=row('adccab',i,(i%43)%5,g);r['page']=g+'r';rr.append(r)
        self.assertEqual(len(u.frame(rr,split,'ZL_EVA')),682)
        split['OWNED0']['split']='val'
        with self.assertRaises(AssertionError):u.frame(rr,split,'ZL_EVA')
        split['OWNED0']['split']='train';rr[-1]['source_index']=0
        with self.assertRaises(AssertionError):u.frame(rr,split,'ZL_EVA')
        ee=u.events([row('adccab')])[0];model=u.Model(ee);e=dict(ee[0],word='unseenlabel',novel=not ee[0]['novel'])
        for k in ('LOCAL','ONSET','RECENT'):self.assertEqual(model.probability(k,e),model.probability(k,ee[0]))
        bad=[dict(group='a',novel=True,bits=dict(LOCAL=2.,ONSET=1.,RECENT=1.5)),dict(group='b',novel=False,bits=dict(LOCAL=2.,ONSET=1.,RECENT=1.5))]
        with self.assertRaises(RuntimeError):u.summarize(bad,{'a','b'},13)

if __name__=='__main__':unittest.main()
