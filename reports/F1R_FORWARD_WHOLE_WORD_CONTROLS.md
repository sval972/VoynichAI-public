_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Do the f1r columns identify literal Latin from whole-word frequencies?

**Close at historical calibration, 1 December 2026.** One column recovered 23 of 24 genuine blocks but also accepted 19 of 24 blocks of independently sampled words. The other recovered 10 of 24 and accepted four blocks written under a wrong key. These are 24 blocks from three authors. Neither column met both the recovery and false-admission requirements. No Voynich word was looked up.

## Which predictions the table forces

Lisa Fagin Davis published a partially legible three-column table in the later hand on Beinecke MS 408 f1r. We inspected her printed figure and replayed the E2366 font comparison against its pinned bytes. In the following table each output is the central EVA spelling for one input Latin letter. The two Latin sequences are offset. A multi-character spelling can occupy one row. This test accepts the same twelve documented correspondences on each side.

| Central spelling | d | a | r | o | f | s | p | b | t | in | n | c |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Left input | a | b | c | e | o | p | s | t | x | f | g | h |
| Right input | b | c | d | f | p | q | t | u | y | g | h | i |

We lowercase Latin, reduce accents, expand æ/œ, write j as i and v as u, and retain k and w. Lookup uses that canonical spelling's literal row. Unknown rows can take any unused value. Every completion preserving the twelve rows produces the same sequence for a word composed solely of these letters. This proves a forward spelling. Other completions or segmentations could produce the same visible string from a different word. If that happens, the source-word rate gives a lower contribution to the surface count and does not give an exact frequency. The controls used distinct opaque values for the missing rows, a favorable case for distinguishing columns.

The left i cell had near-tied Ch/ch template readings, and the left l cell had weak separation. Other rows include a blank, question marks, pasted shapes and uncertain Latin assignments. We gave none of these a single new value. If Ch and ch are deliberately collapsed into a single spelling, eight further left words meet the historical frequency screen (*hic, his, ipsa, ipse, ita, si, sic, sit*). Conversely, allowing the questionable right j/k row as an alternative physical spelling of canonical i removes three of the four right predictions, leaving only *ut*. Neither sensitivity was used to select a winner. The twelve-row conditional result and earlier E2366 closure remain distinct. The latter used middle-sign forecasts and passed one of four Latin trials. Published substitutions, f1r itself and the earlier development exposures supply no prospective target credit. [Davis's figure and imaging credits](https://manuscriptroadtrip.wordpress.com/2024/09/08/multispectral-imaging-and-the-voynich-manuscript/) · [E2366 source and exposure ledger](../literature/notes/MARGINAL_TABLE_FEASIBILITY_2026-11-26.md) · [Earlier decision](E2366_F1R_LATIN_TABLE_DECISION.md)

## Frozen incomplete dictionaries and controls

Virgil, Pliny's Book 16 and the Aquinas ITTB corpus supplied equal-weighted reference frequencies. We retained **every** fully encodable word occurring in two or more references with a mean frequency of at least one per thousand tokens. No manuscript frequency entered selection. In input order, the complete predictions are:

| Column | Latin words | Forced written forms, in the same order |
|---|---|---|
| Left | a, ab, ac, e, ea, esse, est, et, ex, habet, haec, hoc, potest, se, te | d, da, dr, o, od, oppo, opb, ob, ot, cdaob, cdor, cfr, sfbopb, po, bo |
| Right | hic, id, qui, ut | nca, cr, sbc, bp |

The two predicted surface sets have no intersection. All nineteen spellings round-trip through E2366's compound scanner. It would be unsafe to infer this from the individual row labels alone. The full expected frequency vectors are archived. References, frequencies and development calls

The decision uses a simultaneous profile distance averaged across words. It requires a closer fit than the other column and must survive dropping **each** predicted word, including the most frequent. The absolute cutoff of 0.821755 was the least permissive meeting 80% recovery per arm on Livy and Sallust under the specified margin rule. On these development works it already admitted 23 of 32 independently sampled word blocks. Commit `8182ad3f92` fixed the rule before the separate authors were scored. Each author supplied up to eight disjoint 512-token blocks. Authors, editions and genres are the units of generalization. Each near key exchanges two row assignments (a/e on the left or q/d on the right) and leaves the s/t assignments, where present, unchanged. The nonlinguistic control independently draws whole forms from another block of the same book and preserves its donor vocabulary and expected frequencies.

| Held author | Correct left / right (each out of 8) | Wrong-key admissions, left / right | Independent-word admissions, left / right |
|---|---:|---:|---:|
| Vitruvius, *De architectura* | 8 / 1 | 0 / 0 | 8 / 0 |
| Caesar, *Gallic War* | 8 / 2 | 0 / 2 | 6 / 3 |
| Tacitus, *Histories* | 7 / 7 | 0 / 2 | 5 / 7 |

On the two sufficiently long Italian works, Dante and Machiavelli, neither supplied documentary column was admitted in 32 direct challenges. Guicciardini had 438 usable tokens and supplied no 512-token block. The frequent-word-only forced ranking picked the generating column in 24/24 left and 20/24 right Latin blocks. It always picks an answer; it has no refusal calibration. A shuffle of an existing token list preserves every frequency exactly, so no count-only rule can distinguish that shuffle. The independently drawn control above also varies the realized counts. These controls limit any inference about Latin prose, even when the proposed column matches some frequencies. Challenge calls · Historical source receipts · Historical prose editions


A descriptive replay retained the cutoff and sampled eight actual sheet volumes by octile, 145–1,754 tokens in IT and 140–1,770 in ZL. Vitruvius recovered the right key in 3/8 at each set of sizes. Tacitus admitted the near-right key 3/8 at each. Some shorter works lacked space for disjoint source and control blocks. These reused historical works provide a volume check. The missing evidence for a native test is a feature that distinguishes literal substitution from a vocabulary-generating rival after the common short words have been accounted for. **The failure closes this detector. It supplies no verdict about which historical use the marginal writer intended.** Sheet denominators · Volume replay
