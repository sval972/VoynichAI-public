# Reproducing four calculations

[Research history](FINDINGS.md) · [Evidence index](SOURCES.md) · [Python source](reproduce.py)

The input tables contain aggregate observations. Each row has a defined denominator. In particular, a transcription is an editor's reading of the page, and a token is a string between recorded divisions. Either can differ from what the writer intended.

## Run the examples

These commands use only the Python standard library. They were tested on Python 3.13. Run them from the repository root. On Windows you can substitute `py` for `python`.

```sh
python reproduce.py
python -m unittest test_reproduce -v
```

Look for four positive gains, a lower bound of 41 entries, at least 11 exceptions for a list of 30, and two incompatible counter transitions. Try `python reproduce.py --slots 36` to change the proposed list size. These calculations start from tables and do not retrain models or repeat the original tests on reserved pages.

## Word and line endings

In [positions.csv](data/positions.csv), divide `token_final` by `total` to estimate how often the sign ends a token. Divide `line_final` by `token_final` to answer a different question. Given a token ending in that sign, how often does it also end a line? The latter gives about 70% for ZL `m` and 10% for ZL `n`. The two samples use each editor's strict inclusion rules.

## The next initial

[Losses](data/losses.csv) are averages of minus base-two log probability assigned to the observed initial. Lower is better. Each nonoverlapping four-token window contributes three predictions. EVA and STA are two ways to represent the signs in a transcription. They reuse the same windows.

| Column | Information supplied |
| --- | --- |
| context | Position in the window and adjacent lengths capped at three |
| qy | The same information plus a change in the probability of initial q according to preceding final y. The relative probabilities of other initials stay fixed. |
| edge | The full preceding final unit in addition to context |

Subtract `qy` from `context`. For IT in EVA the gain is 2.913613 − 2.860511 = 0.053102 bits per target. The table preserves six decimal places. It cannot recover individual forecasts, their uncertainty or the trained models.

## The counter on f49v

Suppose each of eight distinct signs represents a unique phase in a repeating word counter. Its period must be at least eight. Repeated occurrences of the same ordered pair of signs must span word counts equal modulo that period.

In [tally.csv](data/tally.csv) each row pairs two occurrences. The inclusive ranges allow both readings and intermediate counts. For rows 4 and 12 the possible differences are 1 and 2. Neither is zero or large enough to contain a whole cycle. One contradiction suffices. The second pair provides another example. Passing a pair would still leave all other transitions to check.

## The caption list

Suppose a common list supplies a distinct slot for each caption on a panel. Other panels may reuse the slots. Each panel may rename signs one-to-one and reorder them freely. For example, `aba` and `xyy` both have profile `2+1`. A slot with that profile cannot also supply `xyz`, whose profile is `1+1+1`.

[profiles.csv](data/profiles.csv) counts captions by profile on each panel. Take the largest number in each row, then add those maxima. A panel with three instances of one profile needs at least three slots of that kind, even if every other panel uses fewer. Different profiles cannot share slots. This gives 41. Removing or changing one caption can lower at most one row maximum by one. A list of 30 therefore needs at least 11 exceptions. **Meeting the bound does not prove a list exists.** One consistent renaming must still work across all captions on each panel.

The eight panels come from two physical groups, f71 and f72. Only 92 of 194 locations qualified as agreed single-word captions under a deterministic STA conversion. The other 102 impose no constraints. Different sign units, spelling variants or multiple signs mapping to the same sign change the question.

To apply the idea elsewhere, use `profile(signs)` on a sequence of sign units, count each profile separately within each panel, and fill missing counts with zero. Decide which captions qualify before inspecting the bound. Keep multi-character units together.
