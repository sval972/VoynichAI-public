"""Apply the E2376 frozen known-wheel gate to the sealed masked observations."""
import json
from hashlib import sha256
from pathlib import Path

from tools.radial_reference_bounds import angular_bounds, center_error, index_intervals

ROOT = Path(__file__).resolve().parents[1]/"results/E2376"
HASHES = {"outer":"0cd64af766e5bd9ffe0741292ce812f5c02a62be7de5087771281581ee8d54ee",
          "inner":"85650c024ae3b5d04f892e47d2547ee93ca306e13b95799a703393a145358404"}
MARCH = dict(zip("abcdefg",(6,5,4,3,2,1,7)))


def enroll(role, origin):
    path = ROOT/("narbonne_"+role+"_observations.json")
    raw = path.read_bytes()
    if sha256(raw).hexdigest()!=HASHES[role]:
        raise ValueError("Readings differ from the sealed record")
    rows = json.loads(raw)["rows"]
    radius = {"outer":146,"inner":107}[role]
    # 2.1 source pixels cover 1% even out to 210 px; one pixel ink padding.
    extra = center_error(radius,1.0,2.1)
    return [(v,((lo+origin)/10-extra,(hi+origin)/10+extra)) for _,v,lo,hi in rows]


def independent(index, matching, mark, grace):
    """Enumerate every nearest-station cell with each boundary at its extremes."""
    n=len(index)
    certain,possible=set(),set()
    for i in range(n):
        lo,hi=index[i]
        prev=index[(i-1)%n]
        nxt=index[(i+1)%n]
        lower=(prev[0]+lo-(360 if i==0 else 0))/2
        upper=(hi+nxt[1]+(360 if i==n-1 else 0))/2
        for turn in range(-3,4):
            if max(mark[0]+360*turn,lower)<=min(mark[1]+360*turn,upper)+1e-9:
                possible.add(i)
    # The possible set includes enclosures from independently extreme
    # boundaries, including mutually incompatible positions. Its subset
    # test also covers adjacent matching cells if their union contains a mark.
    allowed = {(i+j)%n for i in matching for j in range(-grace,grace+1)}
    return bool(possible) and possible<=allowed, bool(possible & allowed)


def run():
    origins=json.loads((ROOT/"narbonne_strip_origins.json").read_bytes())
    refs=enroll("inner",origins["inner"])
    marks=enroll("outer",origins["outer"])
    if len(refs)!=28 or len(marks)!=28:
        raise ValueError("Wrong number of independently observed cells")
    index=index_intervals([r for _,r in refs])
    result={}
    for shift in range(28):
        stats={}
        for grace in (0,1):
            low=high=midpoint=0
            for letter,mark in marks:
                if letter=="?":
                    high+=1
                    continue
                hits={(i+shift)%28 for i,(value,_) in enumerate(refs) if value==MARCH[letter]}
                guaranteed,possible=angular_bounds(index,hits,mark,grace)
                crosscheck=independent(index,hits,mark,grace)
                if (guaranteed,possible)!=crosscheck:
                    raise ArithmeticError("The two separate interval implementations disagree")
                low+=int(guaranteed)
                high+=int(possible)
                m=sum(mark)/2
                nearest=min(range(28),key=lambda i:abs((sum(index[i])/2-m+180)%360-180))
                midpoint+=any((nearest-d)%28 in hits for d in range(-grace,grace+1))
            stats["generous" if grace else "strict"]=dict(lower=low,upper=high,midpoint=midpoint)
        result[shift]=stats
    true=result[0]["strict"]["lower"]
    gates={"true_certain_at_least_22":true>=22,
           "both_close_wrong_upper_less_than_true_lower":all(result[s]["strict"]["upper"]<true for s in (11,17)),
           "both_two_station_generous_upper_below_21":all(result[s]["generous"]["upper"]<21 for s in (2,26))}
    return dict(known=27,unknown=1,center_error_pixels=2.1,ink_padding_pixels=1.0,
                observable="angular registration of the March Sunday letter's assigned concurrent",
                shifts=result,gates=gates,passed=all(gates.values()))


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
