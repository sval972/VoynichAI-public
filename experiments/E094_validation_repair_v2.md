# E094 validation repair — empty-corpus fixture and execution-gate deviation

Recorded after the v1 native/control run, before interpretation or independent verification. The first eight-test suite failed in its empty-graph fixture because it called the pre-existing E084 constraint_graph([]), whose documented API rejects an empty corpus. The new weighted-bound function itself accepts an explicit empty graph and was not reached by that failing fixture.

The PowerShell command sequence continued to the production runner after the test process returned nonzero. This is an execution-gate deviation, not a successful pre-run test claim. The original test, production code, started hashes and all v1 outputs remain unchanged. Do not silently relabel the original suite as passed.

A separate v2 test file will construct the empty graph explicitly for the weighted-bound endpoint and also assert the older graph builder's empty-corpus rejection. It otherwise preserves the original fixtures. No algorithm, inputs, endpoint, tokenization, subset choice, output or control rate changes. Independent verification must reconstruct every endpoint directly from words and run the corrected suite before results are interpreted/sealed. The original failure is reproduced into a separately timestamped log for audit; it is not represented as the original pre-run console capture.

Future chained tests/runs in this session must execute through subprocess.run(..., check=True) or explicitly check external exit codes before dependent work.
