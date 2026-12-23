from src.statistics.marked_opener_returns import collect, common, control, observe, summarize


def row(i, words, mark=False, page="f2r", **fields):
    data = dict(folio_group="f2", page=page, locus_number=i, locus_id=f"{page}.{i}",
                locus_type="P0", locator="@", invalid_locus=False, line_analysis_exclusions=[],
                flags=[], alphabet="Eva-", inline_annotations=["$"] if mark else [],
                strict_tokens=words, segments=words or [], boundaries=["certain"]*(len(words or [])-1),
                effective_variables={}, source_line_start=i, source_id="ZL", split="train")
    return dict(data, **fields)


def test_returns_and_missing():
    anchor = row(1, [], True)
    for audit in (False,True):
        assert observe([anchor,row(2,["ol","ol"],True)],audit)["status"]=="yes"
        assert observe([anchor,row(2,["ol"]),row(3,["da"],True)],audit)["status"]=="no"
        assert observe([anchor,row(2,["ol"]),row(3,None,True)],audit)["status"]=="unknown"
        assert observe([anchor,row(2,["ol"]),row(3,None),row(4,["ol"],True)],audit)["status"]=="yes"
        assert observe([anchor,row(3,["ol"],True)],audit)["reason"]=="coordinate_gap_or_reversal"
        assert observe([anchor,row(2,["ol"],True,line_analysis_exclusions=["linked_fragment"])],audit)["reason"]=="role_or_link"
        assert observe([anchor,row(2,["ol"]),row(3,["ol"],inline_annotations=["%","$"])],audit)["reason"]=="internal_start"
        assert observe([row(13,[],True,page="f111r"),row(14,[],True,page="f111r")],audit)["reason"]=="masked"


def test_common_and_control():
    rows = [row(1,[],True),row(2,["ol","ol"],True),row(3,["da","da"],True)]
    other = [dict(r,source_id="IT") for r in rows]
    other[-1] = dict(other[-1],strict_tokens=["qo","qo"])
    panels = collect(rows+other,{"f2":{"split":"train","pages":["f2r"]}},False)
    assert [r["status"] for r in common(panels)]==["yes","unknown"]
    events = list(panels["ZL"].values())
    assert control(events,False)==control(events,True)
    assert control(events,True)["excess"]==1
    assert not summarize(common(panels))["more_than_half"]
