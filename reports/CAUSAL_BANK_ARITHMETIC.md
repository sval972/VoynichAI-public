# Restricting the donor to an earlier line removes the majority

18 December 2026 • **Close this arithmetic question.** On the existing E2338 TRAIN panels, one earlier odd line can supply at most **48.445% in FSG and 49.037% in IT** by the equal-group measure. Even the most favorable single-group omission stays below half. ZL gives 46.498% with enough words under the historical rule, but only 98 lines. Keep ZL descriptive under the stricter joint support requirement.

## What the calculation allowed

Take each retained even line and choose whichever one of the paired odd lines on that page supplies the most words, up to and including the immediate predecessor. “Earlier” refers only to recorded numbering. Line gaps stay intact. Across targets an odd line can be used again. Inside one target each donor occurrence can supply at most one match, with equality or one contiguous insertion or deletion of any length. Words can move freely. The omitted first donor word can match any one target. Count every visible target word in the denominator. Sum matches and words inside each physical group before taking an equal-weight mean across groups.

| Reading | Groups | Pages | Target lines | Target words | Immediate PRED | Once BANK1 | Reusable BANKR | Earlier reusable | Range omitting one group | Share of gain retained |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| FSG | 43 | 90 | 674 | 5,564 | 38.417% | 49.497% | 55.294% | 48.445% | 47.947–48.762% | 59.420% |
| IT | 38 | 68 | 634 | 5,449 | 38.689% | 50.629% | 55.955% | 49.037% | 48.554–49.822% | 59.934% |
| ZL | 17 | 25 | 98 | 774 | 39.569% | 48.070% | 51.579% | 46.498% | 45.871–47.198% | 57.695% |

BANK1 and BANKR allow later sources. BANK1 uses each donor once, BANKR allows reuse. The share is (earlier − PRED)/(BANKR − PRED) using unrounded means. All denominators are positive. Roughly three fifths of the unrestricted improvement survives. This ratio describes compatible matches, not the share of actual copying.

## Checks and decision

The [frozen consequence](../experiments/CAUSAL_COUNT_CONSEQUENCE.md) used the [guarded launcher](../experiments/CAUSAL_LAUNCH_PREPARATION.md) once, clean exit, complete markers, anonymous aggregate SHA-256 `9ea903a962f7221cbf5f88f05cb85daabcd621cdc1c72d1a5953d1937a3fb287`. The initial host environment screen detected inherited Git configuration. The actual isolated Git environment excludes it. A transient Git activity screen delayed launch until quiet intervals and fresh metadata checks passed. No machine setting changed. No retry. Only the three approved single-reading counts went through this process.

The reducer checked the assignment and all omissions against the saved counts. Independent arithmetic on its published aggregate checked schema, panel denominators, the three controls against [E2338](E2338_PAGE_DONOR_BANK_REPORT.md) within 0.05 percentage point, bounds on the number of lines, omission extrema consistent with removing a bounded group, and decisions by exact fractions. Extrema are sufficient to check the half rule. The aggregate alone cannot re-create the omitted groups. Frozen axis logic, original roster and original link correctness remain assumptions.

With ≥12 groups and ≥150 target words all three **exclude** a majority. With ≥12 groups and ≥150 target lines FSG and IT **exclude**, ZL is **insufficient**. Requiring both makes the latter the final classification. Equality would permit. All reported maxima are strictly below half, including IT's closest omission at 49.822%. The different rosters are dependent and are never pooled.

This is an exposed, descriptive mathematical consequence. [Scope](CAUSAL_BANK_MODEL_SCOPE.md) is limited to these particular donors, word operations, targets and weights. An intervening even line, several sources for one line, other changes of spelling or a different writing order can escape the limit. No proof about actual ancestry, chronology, language or a general self-citation model follows. No previous decision changes.

## Exact rates

### FSG

* PRED `301529461600438047687298116052781273/784884633638353206419485755884052900`
* BANK1 `776995922930651710786197216697980929/1569769267276706412838971511768105800`
* BANKR `123997420930619616085705516586146789/224252752468100916119853073109729400`
* Earlier `217278567127439972644882961466742487/448505504936201832239706146219458800`
* Omission minimum `210045251936006975083144851116058887/438075144356290161722503677702727200`
* Omission maximum `5773347184935301147653058790030651/11839868766386220587094693991965600`
* Share of gain retained `34981347054480846418332029561785813/58871782958546937161187196443881106`

### IT

* PRED `199208527974917446330435140674991354509/514900091614034156526351729800854287360`
* BANK1 `7899736197713809587647290009913081417/15603033079213156258374294842450129920`
* BANKR `13719734636137375666033619948616102053/24519051981620674120302463323850204160`
* Earlier `18035270888363588247733532838840017533/36778577972431011180453694985775306240`
* Omission minimum `17387550992897697969859145902855715581/35810720657367037202020703012465429760`
* Omission maximum `17841699425350793452046934444178042237/35810720657367037202020703012465429760`
* Share of gain retained `53285264462172789137834319068768890953/88905899383967442656270878245946788604`

### ZL

* PRED `11352891649715881/28691653004085456`
* BANK1 `6896023637070539/14345826502042728`
* BANKR `44396365304028113/86074959012256368`
* Earlier `40023016425297067/86074959012256368`
* Omission minimum `1615703875806941/3522248962138368`
* Omission maximum `38235993054800395/81011726129182464`
* Share of gain retained `2982170738074712/5168845177440235`
