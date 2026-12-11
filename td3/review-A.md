# Cross-review of pair A (costs) by pair C

TD 3, 11 December 2026. Statement, Step 4: pair C recomputes one cost line of pair A.

| | |
|---|---|
| Work reviewed | `td3/configurations-td3.csv`, produced by `td3/cost_configurations.py` (pair A: <!-- names -->; script and reruns committed by Tasnim, TasB) |
| Reviewers (pair C) | Manal Hassan (manalhdev) <!-- other members of pair C --> |
| Commit before the review | `ff91937` (table of `5d2f83b`) |
| Commit after the fixes | the commit that adds this filled review (`git log -1 -- td3/review-A.md`) |

## What we recomputed

The known subtotal of line 5, the 2-of-3 quorum of the day (120B, 20B, model of the day), at the prices of 2026-12-02. We recomputed it from the token counters of the trace lines, with a separate reading of the CSV files and without using the script.

1. In `traces-td1.csv`, take the 20 rows of `openai/gpt-oss-120b` and the 20 rows of `openai/gpt-oss-20b` (`nature = real`). Sum `tokens_prompt` and `tokens_completion` for each model, and do not add `tokens_reasoning`.
2. Apply the prices of `td3/day-prices.csv`, lines 2 and 3: (input x input price + output x output price) / 1,000,000.
3. The 20 rows of the model of the day have no price, since there is no paid route for it. Check that the line shows N/A and a coverage of 40/60.
4. Check that correct + no answer + wrong = 20 on this line, with our `vote_k_sur_n` (k = 2 of n = 3).

| Item | Value in `configurations-td3.csv` | Value we recomputed | Equal? |
|---|---|---|---|
| Input / output tokens, gpt-oss-120b | 12,814 / 4,997 (line 2, gpt-oss-120b alone) | 12,814 / 4,997 | yes |
| Input / output tokens, gpt-oss-20b | 12,814 / 5,191 (line 1, gpt-oss-20b alone) | 12,814 / 5,191 | yes |
| Input / output tokens, whole line 5 | 38,586 / 12,715 | 38,586 / 12,715 (the 20 replayed rows add 12,958 / 2,527) | yes |
| Known subtotal (USD) | 0.011824 | 0.00777649 + 0.00404714 = 0.01182363, so 0.011824 | yes |
| Coverage | 40/60 | 40 priced calls out of 60 calls with token counters | yes |
| Correct / no answer / wrong | 20 / 0 / 0 | 20 / 0 / 0 | yes |

## What we found

1. Every value of line 5 equals our recomputation: tokens, known subtotal, coverage and outcome.
2. `reports/td3.md`, section 2, wrote the known subtotal of this line as 0.011823: it added the two line totals already rounded to six decimals (0.007776 + 0.004047). The exact sum is 0.01182363, so 0.011824, the value of the table. The same row still said "to confirm with the script", although the script gives 20 / 0 / 0.
3. The CSV committed by hand at 15:16 (`60aae14`) was not valid CSV: names with commas were not quoted, so the rows had 21 to 23 fields. The script rerun of `5d2f83b` (15:17) restored it. From a fresh copy of the repository, `python3 td3/cost_configurations.py` rebuilds a file identical to the committed one, with 21 fields on every row.
4. The real spend of the real calls is written "0 USD", with evidence announced in `td3/evidence/`, but this folder is not in the repository at `ff91937`. Without the Groq plan screenshots, this spend is N/A, not 0.

## What was fixed

- `reports/td3.md`: fixed by Julia in `c43f6dc` (15:34), at the same time as this review: the report now gives 0.011824 and 20 / 0 / 0 without "to confirm".
- Hand-edited CSV: fixed by pair A in `5d2f83b`, before this review; checked here from a fresh copy.
- `td3/evidence/`: fixed by pair A in `8c23b31` (15:35): screenshots of the Groq Free plan of the accounts A, B and D, taken on 11 December 2026 and listed in `td3/preuves-prix-depense.md`. They show the plan of that day; the calls date from 21 October 2026.
