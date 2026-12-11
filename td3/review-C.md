# Cross-review of pair C (analysis) by pair B

TD 3, 11 December 2026. Statement, Step 4: pair B recomputes the tipping point of pair C.

| | |
|---|---|
| Work reviewed | `td3/analysis.md` (pair C: <!-- names -->). This file must exist before the review can start. |
| Reviewers (pair B) | <!-- names and GitHub accounts --> |
| Commit before the review | <!-- short hash --> |
| Commit after the fixes | <!-- short hash --> |

## What we recomputed

**1. The tipping point.** We read in `td3/analysis.md` the two configurations compared, the number that moves and the fixed numbers. Then we write the two total costs per question as equal and solve the equation ourselves:

`calls_1 + (wrong_1 / 20) x E + (no_answer_1 / 20) x A = calls_2 + (wrong_2 / 20) x E + (no_answer_2 / 20) x A`

We check that every figure of the equation is in `td3/configurations-td3.csv`, and that the frequencies are written "x of 20". When the two configurations have the same number of wrong answers, the cost of an error cannot change the decision, so another number must move: we check that `analysis.md` says so.

**2. The 95 % interval** of the frequency that the decision uses, with the Wilson formula (n = 20, z = 1.96, p = observed rate):

```
centre     = (p + z*z / (2*n)) / (1 + z*z / n)
half-width = z * sqrt(p*(1-p)/n + z*z / (4*n*n)) / (1 + z*z / n)
```

| Item | Value in `analysis.md` | Value we recomputed | Equal? |
|---|---|---|---|
| Configurations compared, number that moves | | | |
| Tipping point | | | |
| Side of the use case (cost of an error of the use case vs. tipping point) | | | |
| 95 % interval of the frequency used | | | |
| Decision read again at the upper bound | | | |

**3. The limits.** We check that at least three are written, including the questions that are neither independent nor drawn from real traffic, and the reference values that exist only on this test bench.

## What we found

<!-- Each difference, with its cause. -->

## What was fixed

<!-- The file and the commit of the fix, or "no fix needed" with the reason. -->
