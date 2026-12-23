import json
import unittest
from unittest.mock import patch

from tools import E1353 as study


def invented(groups, n):
    rows = []
    glyphs = 0
    for i in range(n):
        group = groups[i%len(groups)]
        page = group+"r"
        size = 2+(i//len(groups))%6
        stem = "a" if (i//(6*len(groups)))%2 else "b"
        for j,w in enumerate((stem*size,stem*size,"c"*size),1):
            e = dict(source_index=i,locus=f"{page}.{i}",index=j,page=page,group=group,
                     base=list(w),role="OTHER",q=False,y=False,excluded=False,analysis_role="validation")
            rows.append(json.dumps(e,separators=(",",":")))
            glyphs += len(w)
    return ("\n".join(rows)+"\n").encode("ascii"),glyphs


class ReusedConcentrationTests(unittest.TestCase):
    def test_owned_full_projection_and_scoring_in_both_readers(self):
        g = study.base.load(study.GRANT)
        split = {x:dict(split="validation",pages=[x+"r",x+"v"]) for x in g["groups"]}
        source = {}
        sizes = {}
        for v,(n,_) in study.EXPECTED.items():
            source[study.scope.val_path(v)],glyphs = invented(g["groups"],n)
            sizes[v] = (n,glyphs)
        with patch.object(study,"EXPECTED",sizes):
            a,b = [study.run(audit,source.__getitem__,g,split,lambda:None) for audit in (False,True)]
        study.base.near(a,b)
        self.assertEqual(a["outcome"],"REPEAT_CONCENTRATION_TRANSPORT_SUPPORTED")
        self.assertTrue(all(x["passes"] for x in a["support"].values()))
        self.assertEqual([len(a["identity"][v]) for v in study.base.VIEWS],[307,702])

    def test_scope_rejects_group_change_before_any_projection(self):
        g = study.base.load(study.GRANT)
        reg = {k:g[k] for k in study.scope.SCOPE}
        reg["passes_per_file"] = dict(producer=1,auditor=1)
        auth = dict(reg,status="APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY",not_a_new_human_reply=True)
        study.scope.check_scope(reg,g,auth)
        auth["groups"] = [*g["groups"][:-1],"f57"]
        with self.assertRaises(AssertionError):
            study.scope.check_scope(reg,g,auth)

    def test_joint_criterion(self):
        up = dict(mean=.02,low=.01,high=.03)
        zero = dict(mean=0.,low=-.002,high=.003)
        self.assertEqual(study.decide(dict.fromkeys(study.base.VIEWS,zero)),"REUSED_VAL_CONCENTRATION_WITHIN_ZERO_MARGIN")
        self.assertEqual(study.decide(dict(zip(study.base.VIEWS,(up,zero),strict=True))),"UNRESOLVED")
        self.assertEqual(study.decide({}),"UNASSESSABLE_REUSED_VAL_SUPPORT")
