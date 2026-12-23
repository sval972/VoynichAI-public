# Six-block review - Parent constraints and forward spelling forecasts

## In plain language

Drawing two fragments independently works better than taking both
from one longer known word and dropping its middle. Only a minority
of unfamiliar words can come from the tested one-parent rule. Mixing
complete words and fragments improves forecasts even when the model
has to predict width. The simulations still leave too few unfamiliar
endings with possible whole-word splits. The next TRAIN test checks
whether useful fragments must retain their orientation in words.

## Decisions

- E1871 rules out a majority from one known parent under the tested
  central omission rule in both roles. Independent matched parents
  win, and the unrestricted proper-edge forecast remains stronger.
- E1872 predicts width and spelling jointly. It beats the two
  separate branches at identical width marginals and trails a model
  that learns width separately. No full generation pass.
- E1873 is a separate, closed reused evaluation. Keep its outcomes
  quarantined as VAL_EXPOSED_NEVER_TRAIN_DESIGN. Both TRAIN and all
  four authorized reused passes closed. This review draws no TRAIN
  design inference from that evidence.
- E1874 was selected before E1873 reused intake. It compares
  normal, swapped and pooled proper edges at identical cuts and
  source budgets. Both full-size owned phases qualified. Proceed
  on TRAIN only. Park a native space inverse without external
  boundary evidence.

[Matched parents](E1871_SAME_PARENT_MIDDLE_OMISSION_REPORT.md) |
[Forward mixture](E1872_FORWARD_MIXED_SPELLING_REPORT.md) |
[Independent preselection](../experiments/20261108_POST_E1873_TRAIN_PRESELECTION.md)
