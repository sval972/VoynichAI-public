"""Optimistic source-only support bounds and an equal-length three-author rehearsal."""
import json
from itertools import accumulate
from bisect import bisect_right
from math import ceil
from src.statistics.campaign_generators import SCRIPT
from tools.phase1_latin_capacity import OUT, MODES, runs, geometry, records, consumption, save


def main():
    layout = geometry()
    widths = {(page, ordinal): width for page, ordinal, width in layout}
    masks = {}
    for witness, original in (("IT", 2538), ("ZL", 1110)):
        locations = {(r["page"], r["ordinal"]) for r in records("layout.jsonl")
                     if r["witness"] == witness}
        assert len(locations) == original
        sums = list(accumulate(sorted(widths[p] for p in locations)))
        need = ceil(.70 * original)
        masks[witness] = (locations, sums, need)

    bound = {}
    matched = {}
    common = json.loads((OUT / "capacity.json").read_bytes())["three_author_maximum_input_words"]
    for name in ("Vitruvius", "Livy", "Sallust", "Caesar", "Tacitus"):
        spans, _ = runs(name)
        # Giving every word a trailing space overestimates total printed material.
        # Omitting unused rows and taking the narrowest assessed rows helps the rival.
        surfaces = [sum(1 + sum(len(SCRIPT[c]) for c in w) for w in words)
                    for _, _, words in spans]
        bound[name] = dict(longest_surface=max(surfaces), pooled_surface=sum(surfaces),
                           row_ceiling={w:bisect_right(sums, max(surfaces))
                                        for w, (_, sums, _) in masks.items()})
        stock = max(spans, key=lambda s: len(s[2]))[2]
        if len(stock) >= common:
            matched[name] = {}
            for mode in MODES:
                result = consumption(stock[:common], mode, layout)
                matched[name][mode] = dict(rows=result["complete_lines"],
                                           consumed=result["input_consumed"],
                                           at_line=result["cumulative_input_at_every_complete_line"])
    joint = min(v["rows"] for m in matched.values() for v in m.values())
    for m in matched.values():
        for v in m.values():
            v["consumed_to_common_rows"] = v.pop("at_line")[joint-1]
    save("support.json", dict(by_work=bound, common_source_words=common, common_prefix_rows=joint,
         matched=matched, total_layout_width=sum(widths.values()),
         eligible_rows_within_common_prefix={w:sum((p,o) in loc for p,o,_ in layout[:joint])
                                              for w,(loc,_,_) in masks.items()},
         minimum_width_even_with_free_placement={w:sums[n-1] for w,(_,sums,n) in masks.items()},
         row_requirement={w:n for w,(_,_,n) in masks.items()}))


if __name__ == "__main__":
    main()
