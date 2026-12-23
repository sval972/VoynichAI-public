"""Compiled report dependencies, 23 December. No external inputs.
Each atom denotes a particular assertion checked via a particular route.
Any clause suffices for the named narrow proposition, all atoms within
one clause are required. Never evidence for the truth of an event.
"""
from pathlib import Path
import sys

# Assertion -> (source event or analysis, accessible publication family).
# A conservative family can be split for stated sensitivity below.
edges = """
range95 Arizona AICconservation
range68 Arizona AICconservation
combined Arizona Zandbergen
early Arizona ArizonaRelease
expense FerraraStock Gabrieli
agreement FerraraContract Estense
reference1 KassoPanel Volumes
reference2 KassoPanel Glance
five DavisLabels Davis
variation OlderOpinion Zandbergen
ruling ApparentRuling Zandbergen
materials MaterialTests LR022
binding Conservation AICconservation
rebind Conservation Davis
loan LoanCondition YaleAnnual
map ReportedMap Table5
inventory1416 BerryInventory IRHT
inventoryOther BerryInventory CalendarScholarship
payment1485 SavoyMandate Chantilly
paymentOther SavoyMandate Edinburgh
kraus102 KrausDescription DImperio
yale102 YaleDescription YaleCatalogue
numbered KrausDescription DImperio
numberedOther NumberingReport Zandbergen
nominal ReviewExtent Bowern
edition EditionExtent YalePress
date27 Bares EMLO
neal27 Bares Neal
intro27 Bares Zandbergen
heading21 Bares Zandbergen
marci65 Marci Neal
editor65 Marci Zandbergen
marci66 Marci EMLO
marci66y Marci YaleOverview
k1 KinnerJan66 Neal
k1b KinnerJan66 Zandbergen
k2 KinnerJan67 Neal
k2b KinnerJan67 Zandbergen
tenure OfficeRoster Palacky
tenure2 OfficeRoster FHB
price Marci LR029
order1599 ChamberOrder Guzy
settlement1599 Settlement Guzy
offer11 DealerDating Zandbergen
neg12 DealerDating Zandbergen
purchase12 DealerHistory YaleNews
family FamilyStatement Potenza
census EstateCatalogue Zandbergen
crossref Ruysschaert Zandbergen
show2 ChicagoShow InstituteReport
show3 ChicagoShow InstituteAPI
press Tribune Zandbergen
shares Probate Katz
succession ShortHistory YaleOverview
approval SaleApproval Katz
saleK Purchase61 Katz
saleD Purchase61 DImperio
ask1 ResaleK Katz
ask2 ResaleOther Zandbergen
giftBook GiftVolume YaleCatalogue
giftNews GiftVolume YaleNews
giftFiles GiftPapers YaleFindingAid
"""
# Positive anchors for each row of the fact sheet. Missing links remain missing.
rules = """
01a Both-reported-bands range95+range68
01b Combined-qualification combined
01c Broad-period early|range95|combined
02a Stock-and-commission expense+agreement
02b Competing-reference-years reference1+reference2
03a Five-label-proposal five
03b Earlier-variation variation
04 Apparent-absence ruling
05a Material-comparison materials
05b Estate-and-later-payment inventory1416+payment1485|inventoryOther+payment1485|inventory1416+paymentOther|inventoryOther+paymentOther
06a Later-binding-report binding|rebind
06b Separate-loan-task loan
06c Adopted-map map
07a Report-of-102 kraus102|yale102
07b Endpoint-116 numbered|numberedOther
07c Review-116 nominal
07d Printed-pagination edition
08a April-27 date27|neal27|intro27
08b Variant-21 heading21
09a August-1665-reading marci65|editor65
09b August-1666-label marci66|marci66y
09c Two-different-inquiries k1+k2|k1+k2b|k1b+k2|k1b+k2b
09d Same-local-tenure tenure|tenure2
10a Price-hearsay price
10b Two-account-steps order1599+settlement1599
11a Offer-1911 offer11
11b Negotiation-1912 neg12
11c Conventional-purchase purchase12
11d Family-declaration family
11e Estate-and-sale-crosswalk census+crossref
12a Show-dates-conflict show2+show3
12b Institutional-show-plus-press show2+press|show3+press
13a Split-interests shares
13b Simplified-succession succession
14a Approval approval
14b Purchase-date saleK|saleD
14c Asking-price-conflict ask1+ask2
15 Receiving-institution giftBook|giftNews
16 Accompanying-papers giftFiles
"""


def decode():
    edge = {}
    for row in edges.strip().splitlines():
        a, obs, route = row.split()
        assert a not in edge
        edge[a] = (obs, route)
    forms = {}
    for row in rules.strip().splitlines():
        key, label, expr = row.split()
        assert (key,label) not in forms
        forms[key,label] = [set(term.split("+")) for term in expr.split("|")]
    assert set.union(*(x for terms in forms.values() for x in terms)) == set(edge)
    assert {int(k[:2]) for k,_ in forms} == set(range(1,17))
    return edge, forms


def fatal(edge, terms, axis):
    # Compare explicit single-family deletions with intersection of clause supports.
    roots = {x[axis] for x in edge.values()}
    lost = {r for r in roots if not any(all(edge[a][axis] != r for a in t) for t in terms)}
    assert lost == set.intersection(*({edge[a][axis] for a in t} for t in terms))
    return ",".join(sorted(lost)) or "-"


def test():
    fixture = {"english":("note","archive"), "mirror":("note","archive"),
               "french":("note","edition"), "other":("event2","archive"),
               "rival":("event3","edition")}
    def f(expr):
        return tuple(fatal(fixture,[set(t) for t in expr],i) for i in (0,1))
    assert f([["english"],["mirror"]]) == ("note","archive")
    assert f([["english"],["french"]]) == ("note","-")
    assert f([["english"],["other"]]) == ("-","archive")
    assert f([["english","other"]]) == ("event2,note","archive")
    assert f([["english","rival"]]) == ("event3,note","archive,edition")
    assert f([["english"],["rival"]]) == ("-","-")
    assert f([["english"]]) == ("note","archive")


def report():
    test()
    edge, forms = decode()
    out = ["row\tanchor\tloses_on_observation_removal\tloses_on_route_removal"]
    for (key, label), terms in forms.items():
        out.append("\t".join([key,label,fatal(edge,terms,0),fatal(edge,terms,1)]))
    assert "09c\tTwo-different-inquiries\tKinnerJan66,KinnerJan67\t-" in out
    assert "12b\tInstitutional-show-plus-press\tChicagoShow,Tribune\tZandbergen" in out
    assert "14b\tPurchase-date\tPurchase61\t-" in out
    split = dict(edge, saleD=("OtherReport","DImperio"),
                 tenure2=("OtherRoster","FHB"), yale102=("KrausDescription","YaleCatalogue"))
    assert fatal(split,[{"saleD"},{"saleK"}],0) == "-"
    assert fatal(split,[{"tenure"},{"tenure2"}],0) == "-"
    assert fatal(split,[{"kraus102"},{"yale102"}],0) == "KrausDescription"
    print(len(edge), "assertions,", len(forms), "anchors")
    return "\n".join(out)+"\n"


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]/"reports/history_crosscheck"
    path = root/"loss.tsv"
    expected = report()
    if sys.argv[1:] == ["--create"]:
        with path.open("x",encoding="utf8",newline="") as out:
            out.write(expected)
    assert path.read_text(encoding="utf8") == expected
