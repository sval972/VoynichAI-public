import sys,unittest
from itertools import permutations
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from historical_word_challenge import adjudicate,BASE_SCALE,verify_code
from historical_word_grade import grade
from release_historical_word_challenge import authentic, ID, REVIEW, sha


class FreshChallenge(unittest.TestCase):
    def test_scaled_exclusion_and_bruteforce(self):
        verify_code(Path(__file__).resolve().parents[1]/"tools")
        for data in ([[1,0,3],[0,8,2],[1,1,1]], [[5,6,6],[4,7,5],[9,9,9]], [[1,1,0],[1,1,0],[1,1,0]]):
            costs=[[v*BASE_SCALE for v in r] for r in data]
            n=len(data)
            opts=[(sum(costs[i][j] for i,j in enumerate(p)),p) for p in permutations(range(n))]
            best=min(x for x,p in opts)
            expected=[]
            for i in range(n):
                choices={p[i] for x,p in opts if x==best}
                expected.append(choices.pop() if len(choices)==1 else None)
            got=adjudicate(costs,list(range(n)),list(range(n)))
            self.assertEqual(best/(n*BASE_SCALE),got["loss"])
            self.assertEqual(expected,list(got["choices"].values()))

    def test_bound_release_envelope(self):
        raw=b"PROCEED AS FROZEN\nSynthetic only."
        req=dict(id=ID,parent_id=None,stage="historical-only pre-target methods review",
                 expected_filename=REVIEW,packet_sha256=sha(b"A"),prompt_sha256=sha(b"B"))
        claim=dict(id=ID,claim_token="synthetic-token")
        ret=dict(id=ID,claim_token=claim["claim_token"],filename=REVIEW,result_sha256=sha(raw),
                 packet_sha256=sha(b"A"),prompt_sha256=sha(b"B"))
        self.assertTrue(authentic(req,claim,ret,raw,b"A",b"B"))
        self.assertFalse(authentic(req,claim,ret,raw+b"changed",b"A",b"B"))
        self.assertFalse(authentic(req,{**claim,"claim_token":"other"},ret,raw,b"A",b"B"))
        self.assertFalse(authentic({**req,"stage":"other"},claim,ret,raw,b"A",b"B"))

    def test_missing_key_wrong_family_and_abstention(self):
        roles={r:"id_"+r for r in ("query","copy","relative","broken","foil1","foil2")}
        answers={i:{"copy":[i],"relative":[i] if i<5 else []} for i in range(7)}
        key={"p":{"roles":roles,"answers":answers,"block":"example"}}
        scores={"p":{v:{"full":{"choices":{i:i for i in range(7)},"loss":.7}} for k,v in roles.items() if k!="query"}}
        scores["p"][roles["foil1"]]["full"]["loss"]=.4
        data=grade(scores,key,{"full":.5})["p"]["methods"]["full"]
        self.assertEqual(2,data["conditional"]["relative"]["wrong_on_missing"])
        for val in data["offers"].values():
            self.assertEqual(("wrong",7),(val["list"],val["words"]["wrong"]))
        scores["p"][roles["relative"]]["full"]["loss"]=.4
        res=grade(scores,key,{"full":.5})["p"]["methods"]["full"]["offers"]["genuine"]
        self.assertEqual("abstain",res["list"])
        self.assertEqual(7,res["words"]["abstain"])
        self.assertEqual(2,res["words"]["abstain_on_missing"])
