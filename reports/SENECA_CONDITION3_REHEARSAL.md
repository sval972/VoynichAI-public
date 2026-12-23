_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Condition 3 | Full invented rehearsal


### Measured workload

The frozen pipeline processed 72 offers. Audit reproduced 216 serialized returns byte for byte (72 each for fit, admission and forecast) and checked the saved baseline and exchange batches. The 36 joint admissions exceed the minimum of 24. Two jointly admitted offers reached the [94-pair maximum](SENECA_CONDITION3_PILOT.md). Two admitted offers had two prefix-unseen grade handles in both views, and two had three. The largest number of completion assignments actually observed was six.

| Synthetic role, 12 each | Joint admissions | Largest eligible list | Largest F bank | Largest L bank | Largest bank selected in any view |
|---|---:|---:|---:|---:|---:|
| Full | 12 | 94 | 1,304 | 326 | 326 |
| Cycle | 12 | 94 | 1,304 | 326 | 326 |
| French only | 0 | 94 | 1,304 | 326 | — |
| Switched | 0 | 94 | 1,304 | 326 | 323 |
| Shuffled | 0 | 45 | 1,304 | 326 | — |
| Outside | 12 | 17 | 1,304 | 326 | 326 |

Of 288 banks, 124 reached 1,304 keys and 144 had at least 1,290. The largest banks were rivals. A single view can select a bank even without joint admission. Eligible lists exist also for refused offers, but only admitted views evaluate the exchange likelihoods. The test did not combine a 1,304-key selected bank, 94 rivals and large completion sets. No synthetic admission or score measures real historical or manuscript accuracy.

### Headroom

| Stage | CPU seconds / limit | Maximum case seconds | Peak working set bytes |
|---|---:|---:|---:|
| Prepare | 0.40625 / 60 | — | 41,472,000 |
| Fit | 24.625 / 450 | 1.750 | 70,082,560 |
| Admit | 10.59375 / 180 | 0.328125 | 55,967,744 |
| Forecast | 35.9375 / 3,150 | 4.0625 | 55,959,552 |
| Audit | 70.3125 / 3,360 | 4.484375 | 73,838,592 |

Summed recorded CPU was 141.875 of 7,200 seconds. Each stage used under 6% of its cap. The largest timed case used under 5% of 90 seconds, including refit and readmission on audit. Peak working set stayed under 14% of 512 MiB. The 19,019,284 bank bytes used 56.7% of 32 MiB. Maximum comparison output per offer was 14,379 bytes of 3 MiB, with 276,703 bytes across offers. The 480 files totaled 19,764,599 bytes. The stress case in [earlier isolated work](SENECA_INVENTED_INTEGRATION.md) still demonstrates possible completion overflows at other support sizes. Historical capacity remains unknown.

### Evidence

Numeric stage and per-offer evidence SHA-256 `ff291a1145d31db02af38d7266701f9a2511e83aaf9fb43fdc7b3e5537513cef` includes full stage seals, per-offer timing, per-view bank sizes, admission, coverage and resource figures. The [read-only evidence check on a completed run](../tools/seneca_rehearsal_evidence.py) verifies the parent chain, exact stage files, all linked forecast artifacts and the inventory against stored records. Original scratch files remain exclusively under `tmp/artificial-seneca-pressure-v1`. The digest of the canonical mapping of relative paths to file hashes there is `74e06ad8eccce3355a1992d654489782adaf01b87c4793d4840f4c569c8f81c1`. Audit seal `ef9975d7adff9c836446e106710805e85854b64c94f11a088469b89cb8720844`. Preserve without rerunning.
