# Cross-review of pair B (outcomes and decision) by pair A

TD 3, 11 December 2026. Statement, Step 4: pair A recomputes one decision of pair B.

| | |
|---|---|
| Work reviewed | `td3/decision.md`, `td3/slide3.md` (pair B: ines729, axel12334556, Marieseka) |
| Reviewers (pair A) | Tasnim (TasB, TazBrks), Jonas (Daiki4529) |
| Commit before the review | `372c7ca` (`td3/decision.md` as of `e56273e`) |
| Commit after the fixes | no fix at this commit: see "What was fixed" |

## What we recomputed

We recomputed the decision for the use case "figure shown to a customer": the outcomes of the chosen configuration (routing rule with quorum check), and whether the figures really designate it.

1. For each of the 20 questions, take its family (`questions-td1.json`, field `type`) and the check that `td2/C-routing/routing-rule.md` gives it: 2-of-3 on period and product list, 3-of-5 on age.
2. Read the result of that quorum in the vote table of TD 2 (`td2/C-routing/vote-td2.md`), and compare each delivered value with `reference-td1.csv`.
3. Count correct, no answer and wrong per family, then in total.
4. Check the statement's rule: a figure shown to a customer needs a quorum or a deterministic check, for the fallback model too.
5. Check that `decision.md` gives the cost of an error and the cost of an abstention in USD, with their origin, and the total cost per question of at least three configurations: calls per question + (wrong / 20) x cost of an error + (no answer / 20) x cost of an abstention.

Steps 1 to 3 were done without `td3/cost_configurations.py`: the 20 values of the last real attempt of each model were read in `traces-td1.csv`, the quorum counted by hand (strict majority, an error stays in n without a vote), and each kept value compared with `reference-td1.csv` after the decision.

| Family | Questions | Correct / no answer / wrong in `decision.md` | Recomputed | Equal? |
|---|---|---|---|---|
| F1 period, F3 product list | 10 | 10 / 0 / 0 | 10 / 0 / 0 | yes |
| F2 age on a date | 8 | 4 / 4 / 0 | 4 / 4 / 0 (no answer: C02, C09, C15, C17) | yes |
| F2b age at the order | 2 | 1 / 1 / 0 | 1 / 1 / 0 (no answer: C10) | yes |
| Total | 20 | 15 / 5 / 0 | 15 / 5 / 0 | yes |

Two values of 0 are delivered, C06 and C14 (`td2/C-routing/vote-td2.md`, lines 12 and 20). The check of a value of 0 (`COUNT(*)` of the kept rows, then the reference query) returns 0 on both, so both stay correct: the total does not change.

| Check | Present in `decision.md`? |
|---|---|
| Cost of an error in USD, with its origin | no: the cost of an error is described (wrong figure to a customer, loss of trust, support ticket, dispute), with no amount |
| Cost of an abstention in USD, with its origin | no: described as a human review, with no amount; "the cost of human review is not quantified" (section Limitations) |
| Total cost per question of 3 configurations | no: only the API equivalent per question is given, and it is N/A for the chosen configuration |
| The recommended configuration is the one the figures designate | yes, with a condition: on these 20 questions it is the only configuration for customers with 0 wrong answers and no replayed member. `td3/analysis.md` (section 1) shows that it beats the 2-of-3 panel as soon as an error costs more than an abstention plus 0.004047 USD, and gpt-oss-120b alone at the upper bound of its interval as soon as an error costs more than about 1.55 abstentions |

## What we found

1. **Outcomes: no difference.** The 15 / 5 / 0 of the chosen configuration, and each family, equal our recomputation (`td3/decision.md`, table "Chosen configuration").
2. **Fallback: the check is kept.** In `td2/C-routing/routing-rule.md` (table "The rule"), the check depends on the use and the family, not on the model called first: when gpt-oss-20b or gpt-oss-120b is unavailable, the customer figure still goes through the 2-of-3 or 3-of-5 quorum. `decision.md` does not say it in words.
3. **Missing: cost of an error and of an abstention in USD.** `decision.md` gives their order (an error costs more than an abstention) but no amount and no origin. Without them, the total cost per question (calls + wrong / 20 x E + no answer / 20 x A) cannot be computed for any configuration, and the statement asks for it for at least three.
4. **Consequence on the decision.** The choice rests on the order E > A, not on figures. `td3/analysis.md` keeps E and A as symbols for the same reason; its tipping points show that the choice holds for any E above about 1.55 x A, which is a reasonable order for a figure shown to a customer, but it is not shown with amounts.
5. **The call cost of the chosen configuration is N/A** (60/90 calls priced, Cohere and Dots have no billed route). A total cost per question would need, in addition to E and A, a stated assumption for these 30 calls, or a lower bound labelled as such.

## What was fixed

No fix at this commit. To fix by pair B in `td3/decision.md`:

- add a cost of an abstention A in USD with its origin, for example the time of one human review x an hourly cost, both stated as assumptions;
- add a cost of an error E in USD with its origin, for example as a number of human reviews (support ticket, correction sent to the customer), stated as an assumption;
- add the total cost per question of at least three configurations (gpt-oss-120b alone, the 2-of-3 panel, the chosen configuration), with the call cost as a lower bound where it is N/A;
- add one sentence on the fallback: the check of the customer figure applies whatever model is called first.

Findings 1 and 2 need no fix.
