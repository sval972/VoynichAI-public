from tools.proba_cycle_joins import catalog, locate, pieces, relation


def test_published_opportunity_frame_and_local_cycle_checks():
    source, uncertainty = catalog()
    parts = [locate(label, tokens, refs, source) for label, tokens, refs in pieces()]
    edges = {a["id"] + "-" + b["id"]: relation(a, b, uncertainty)
             for a, b in zip(parts, parts[1:])}
    assert len(parts) == 57 and len(edges) == 56
    assert sum(e["boundary"] == "within verse" for e in edges.values()) == 22
    # Recount within the actual source lines without the cumulative counters.
    count = lambda words: "".join(words).count("e")
    assert (1 - count(source["A7.813"][1])) % 3 == edges["385b-386a"]["source_delta"] == 2
    span = count(source["A7.100"][1][3:]) + count(source["A7.101"][1][:2]) + 1
    assert span % 3 == edges["408a-408b"]["source_delta"] == 2
    assert (count(source["A4.238"][1][5:]) + 1) % 3 == edges["413a-414a"]["source_delta"] == 1
    assert edges["390b-391a"]["conservative"] == "fragment variants or attribution"
    assert edges["386b-387a"]["source_delta"] is None
