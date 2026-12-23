_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Pre-source guard-version correction

Version2's synthetic checks passed, but manual review found the final checker
still named the original failed qualification_v1 guard. A real final check
would have rejected that known source-free failure. Before any source request,
preserve v1/v2 code/results and build v3 against qualification_v3, including new
changes no source-selection/byte/container rule. The freezer must explicitly
verify the successful real v3 guard and preserve the failed v1 separately.
