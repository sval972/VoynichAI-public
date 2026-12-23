# E343: numerical conditional MAP fitting qualified

All five registered numerical gates PASS. The practical log-domain implementation matches the exact toy archive and a separate high-precision reference. This establishes arithmetic readiness for new controls, not detection, convergence or manuscript evidence. [Protocol](../experiments/E343_log_domain_conditional_MAP_protocol.md); [validation](../results/E343/v1/validation.json).

## Calculation and verification

The conditional edit law and regularized objective are unchanged from E342. Previous observed strings are fixed, output length is generated, early STOP may ignore an input suffix, and complete-word probabilities sum all compatible labelled paths. The mixture component is chosen once per word. Positive action/emission priors maintain support. Log arithmetic avoids discarding a word when its linear probability underflows.

All315 posterior cases and36 one-step update certificates match the exact E342 archive within the frozen tolerances. The objective comparison uses one tenth of the logarithm of the exact product. Twelve fitting histories retain all16 iterations, giving192 updates. Independent recursive rational enumeration verifies the first two updates of each history,24 in total. A separate80-digit Decimal ordinary-probability implementation verifies all192 updates and the three stress cases. It imports no production probability code, but shares the forward/backward equations; E342’s enumerative audit remains the mathematical qualification.

There are9,170 scalar comparisons. Stress probability-log absolute errors are [7.275957614183426e-12, 1.4779288903810084e-12, 1.000444171950221e-11]; two stress probabilities lie below the smallest positive binary64 linear value, yet their log probabilities are finite and agree. Stress posterior moments and all short-case parameter/count comparisons meet their respective frozen tolerances. Row normalization, positivity, conservation, mixture responsibilities and typed limits pass. Fourteen scientific fixtures check early stopping, equal-character substitution, duplicates, invalid/nonfinite inputs, mixture endpoints and objective-decrease refusal.

One binary64 objective change is negative within the registered tolerance and is explicitly retained. The Decimal reference has zero negative changes. No tolerance was changed and no negative change is called exact monotonicity. An objective decrease beyond tolerance raises a typed error. The fixed16-iteration budget is not a convergence claim, maximum-likelihood estimate or proof of a global optimum.

Producer arithmetic 0.377s / peak 23.25MiB; independent numerical work 1.204s / total 46.472s including 37,535 prior bindings. Both guards closed with no physical storage fault. No corpus or protected text, GPU, Azure, publication, contact or reset.

## Next scientific gate

Freeze new positive full-word-edit and non-copying controls, use the same observed strings for the old heuristic and new fitting operators, and measure predictions on separately reserved outputs. Report support/fallback and every arm. A better training objective alone may worsen prediction; any such failure blocks automatic native adoption. Natural-language controls and native exposure/support gates remain separate. E340 and all closed parameter grids are unchanged.

## Plain-language explanation

**Question.** Can the improved fitting calculation run reliably on longer strings and repeated training steps?

**Approach.** Compare its numerical answers with exact small examples and a separate calculation using much higher precision, including very unlikely strings.

**Findings.** It passed the registered comparisons. The log calculation handles probabilities ordinary floating-point numbers cannot represent.

**Limitations.** One tiny rounding decrease is preserved. Sixteen training steps do not prove convergence, useful prediction or a writing mechanism.

**Next step.** Test whether it predicts new copying and non-copying examples better, then use ordinary-language controls before considering manuscript data.
