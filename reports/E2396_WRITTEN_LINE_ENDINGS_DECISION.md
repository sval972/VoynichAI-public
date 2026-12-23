_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2396 decision — the written-ending alternation diagnostic did not qualify

**The two witnesses supplied 118 agreed quartets on 25 parchment sheets. Removing f77, or its whole sheet, left 90. The registered minimum was 100 on every omission.** The formal decision is insufficient support. Independently of that shortfall, all three full panels missed the required three-point alternating suffix lead. On the agreed panel alternating pairs matched on their final two written characters in 10.99% of opportunities, versus 11.40% for the nested pairing.

Each quartet contributes two comparisons under each arrangement. A pair of identical whole words never earns a suffix or prefix hit but remains in the twice-window denominator. Rates are averaged equally across contributing original physical groups. S is the alternating suffix rate minus the stronger adjacent or nested rival. P is the equivalent prefix margin with its own strongest rival. Required margins were S ≥3 and S−P ≥2 percentage points throughout. Exact whole-word rates below are fractions of opportunities.

| Panel | Windows / metadata ceiling | Groups | Sheets / metadata ceiling | Whole-word rates, adjacent / alternating / nested | S, pp | S−P, pp |
|---|---:|---:|---:|---|---:|---:|
| IT | 365 / 664 | 33 | 30 / 32 | 97/11880 / 2759/163350 / 19/2160 | +0.155 | +2.748 |
| ZL | 177 / 657 | 30 | 28 / 32 | 187/16800 / 1/600 / 103/14400 | -0.654 | +3.534 |
| Agreed | 118 / 627 | 26 | 25 / 32 | 1/104 / 1/312 / 3/208 | -0.415 | +4.818 |

There were **157 jointly readable four-address windows** (metadata ceiling 627), of which 39 disagreed on at least one entire terminal word. Another 208 windows were readable in IT alone and 20 in ZL alone. The frozen output saved the size of the readable intersection and sheet counts for each scored panel. Its intermediate intersection spans **25–28 sheets**: it contains every agreed sheet and can use only sheets represented by both witnesses. Its exact sheet roster was not saved. All observed counts and the sheet bound are below their metadata ceilings.

**Finite sensitivity.** Over the full panel and every single contributing group or parchment-sheet deletion, S ranged from −1.012 to +1.722 pp in IT, −2.400 to +1.595 in ZL, and −2.432 to +1.568 in the agreed panel. The S−P ranges were +1.373 to +3.875, +1.357 to +5.572 and +2.011 to +7.011 pp respectively. Thus the initial-two comparison could clear its margin even though the direct suffix advantage never reached three points. The smallest individual-witness deletion panels had 320 IT and 149 ZL windows. Both failed support checks occurred on the agreed panel and removed the same 28 windows. Full exact rates, adjacent analogues, independent-window optimistic ceilings, row losses, and all omission numerators are in the released result. A group with only one window still had the same full-group weight as a larger group. [Full finite panels and omissions](../results/E2396/result.json)


| Stage | Wall seconds | Stage output bytes | File | Bytes | SHA-256 |
|---|---:|---:|---|---:|---|
| producer | 1.3252 | 119,328 | started.json | 270 | `ef0cc2456bab5b6ce390e3018166dcd1dcc27b0c7cc0d8806096a4e4ba81a8e7` |
| producer | 1.3252 | 119,328 | result.json | 119,058 | `54e6a093119307320b68fadc5c48a5b1d05eb305811e0fa5c41d68f437d15951` |
| replay | 1.5457 | 424 | audit_started.json | 270 | `ef0cc2456bab5b6ce390e3018166dcd1dcc27b0c7cc0d8806096a4e4ba81a8e7` |
| replay | 1.5457 | 424 | audit.json | 154 | `45c07dc443a423430567cd2ac1e8447d74e89167b7d021e02cf892d654e298e4` |

The replay shares the E719 source adapter, source and split pins, page whitelist, row-count assertions and sheet spans. It independently forms the four-row slices and scores all six unordered edges under the same frozen eligibility definitions. Byte identity establishes agreement between the two implementations. The inherited E2340 endpoint, alphabet, annotation rules and E2341 ceiling have no new independent validation from that agreement. [Replay receipt](../results/E2396/audit.json)

**Scope.** This closes the two-character positional diagnostic on a finite, previously exposed TRAIN roster. No significance or population inference follows. The records do not identify a stanza phase, rhyme, sounds, meanings or language. In the independent Folger control, moving line breaks while holding words fixed erased a large written-ending advantage. In the two Egils saga copies, zero fully assessable verse quartets occupied four complete successive physical lines. Those historical observations explain a limitation of this test; they do not change its thresholds or provide positive evidence about the manuscript. [Paired reflows](HISTORICAL_ENDING_REFLOW_CONTROL.md) · [Verse geometry](EGILS_VERSE_PHYSICAL_VISIBILITY.md)
