# Cross-review of pair B (outcomes and decision) by pair A

TD 3, 11 December 2026. Statement, Step 4: pair A recomputes one decision of pair B.

| | |
|---|---|
| Work reviewed | `td3/decision-td3.md`, `td3/slide3.md` (pair B: <!-- names -->) |
| Reviewers (pair A) | <!-- names and GitHub accounts --> |
| Commit before the review | <!-- short hash --> |
| Commit after the fixes | <!-- short hash --> |

## What we recomputed

We recomputed the decision for the use case "figure shown to a customer": the outcomes of the chosen configuration (routing rule with quorum check), and whether the figures really designate it.

1. For each of the 20 questions, take its family (`questions-td1.json`, field `type`) and the check that `td2/C-routing/routing-rule.md` gives it: 2-of-3 on period and product list, 3-of-5 on age.
2. Read the result of that quorum in the vote table of TD 2 (`td2/C-routing/vote-td2.md`), and compare each delivered value with `reference-td1.csv`.
3. Count correct, no answer and wrong per family, then in total.
4. Check the statement's rule: a figure shown to a customer needs a quorum or a deterministic check, for the fallback model too.
5. Check that `decision-td3.md` gives the cost of an error and the cost of an abstention in USD, with their origin, and the total cost per question of at least three configurations: calls per question + (wrong / 20) x cost of an error + (no answer / 20) x cost of an abstention.

| Family | Questions | Correct / no answer / wrong in `decision-td3.md` | Recomputed | Equal? |
|---|---|---|---|---|
| F1 period, F3 product list | 10 | 10 / 0 / 0 | | |
| F2 age on a date | 8 | 4 / 4 / 0 | | |
| F2b age at the order | 2 | 1 / 1 / 0 | | |
| Total | 20 | 15 / 5 / 0 | | |

| Check | Present in `decision-td3.md`? |
|---|---|
| Cost of an error in USD, with its origin | |
| Cost of an abstention in USD, with its origin | |
| Total cost per question of 3 configurations | |
| The recommended configuration is the one the figures designate | |

## What we found

<!-- Each difference or missing item, with the file and the line. -->

## What was fixed

<!-- The file and the commit of the fix, or "no fix needed" with the reason. -->
