# One shared rule fits the inverse-v101 caption lengths in 30 slots

Choose length **4** whenever the complete set of possible lengths is **{3,4}**. For every other allowed-length set, choose its shortest member. Applying that rule to all 92 released caption observations gives a verified assignment using 30 slots. The always-shortest rule requires 32 and the always-longest requires 34. These floors are exact for those two specified policies. The successful rule was found on these panels and has no independent historical validation.

| Slot length | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Slots needed by the shared rule | 2 | 5 | 9 | 6 | 5 | 2 | 1 |

For each length, a common stock must cover the panel needing the most slots of that length. Those maxima suffice because captions may use any slot of their assigned length, once per panel. An independent check removed one slot for every caption on each panel and verified that every stock count was needed by at least one panel. The search tried a single choice for every occurrence of each of the 17 distinct sets. Its first witness arrived at node 12. A smaller global-policy stock might also exist. E2408's 28-slot inverse-v101 witness allowed choices to differ between occurrences of the same set. Neither construction establishes that the same words occur on different pages.

The pre-computation freeze was commit `3aca539e83`. The loader verified the original E2408 input hash and projected only the anonymous v101 sets. The invented comparison checked 162 tiny decisions, plus corruption and interruption. The released analysis used 0.015625 CPU seconds and 23,609,344 peak working-set bytes. [Frozen procedure](../experiments/RELEASED_V101_GLOBAL_POLICY.md) · Complete choice function and slot stock · Resources
