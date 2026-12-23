import unittest

from src.statistics.campaign_calibration import FIT, assign, closest, delta
from src.statistics.campaign_prediction import predict, section_divergence
from tools.campaign_atlas_relations import merge


class CalibrationDesignTests(unittest.TestCase):
    def test_fit_cannot_see_reserved_metrics(self):
        samples=[{"statistics":{str(i):({"a":1.} if i in (3,4,9,10,11,12) else x)
                                 for i in range(1,28)}} for x in (1.,2.)]
        target={"statistics":dict(samples[0]["statistics"])}
        target["statistics"]["14"]=1000
        self.assertEqual(closest(target,samples,dict.fromkeys(FIT,1)),0)
        self.assertEqual(delta(3,{"a":1.},{"b":1.}),1.)
        self.assertIsNone(delta(13,{1:1},{2:1}))

    def test_all_omissions_required_to_separate(self):
        values={"a":{"scores":[.1]*5},"b":{"scores":[.5]*4+[.12]}}
        settings={"bands":{"a":.8,"b":.8},"margin":.1}
        self.assertEqual(assign(values,settings)["status"],"tie")
        values["b"]["scores"][-1]=.3
        self.assertEqual(assign(values,settings)["accepted"],["a"])
        self.assertEqual(assign({"a":None,"b":values["b"]},settings)["status"],"unsupported")

    def test_independent_opener_groups_and_hand_section(self):
        base=dict(fold=0,group="g0",page="p",words=["aaa","yy","q"],end=False,
                  start=False,ordinal=1,hand="1",section="P",**{"class":"A"})
        rows=[base,dict(base,fold=1,group="g1",page="s")]
        opens=[dict(group="open"+str(i),fold=i,words=("aaa","a","a")) for i in range(2)]
        _,support,_=predict(rows,with_laws=False,openings=opens)
        self.assertEqual(support[25]["groups"],2)
        with self.assertRaises(ValueError):
            predict(rows,False,[dict(opens[0],group="g1")])
        rows=[base,dict(base,section="Z"),dict(base,group="g1")]
        self.assertEqual(section_divergence(rows),(None,0))

    def test_foldout_attachment_must_match_physical_side(self):
        image=[dict(file="1.jpg",label="102v (part)",sha256="xx")]
        entries=[dict(inscription_id="f102v2.1",page="f102v2")]
        row=dict(id="f102v2.1",canvas="1",no_assignment=True,owners=[dict(id="j",basis="enclosure")],
                 selection="j",decision="proposed",roi=[1,2,3,4])
        result=merge(entries,dict(inscriptions=[row]),image)
        self.assertEqual(sum(r["selected"] for r in result),1)
        with self.assertRaises(ValueError):
            merge(entries,dict(inscriptions=[row]),[dict(image[0],label="102r (part)")])
