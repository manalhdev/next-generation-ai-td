# Cross-review of pair A (costs) by pair C

TD 3, 11 December 2026. Statement, Step 4: pair C recomputes one cost line of pair A.

| | |
|---|---|
| Work reviewed | `td3/configurations-td3.csv`, produced by `td3/cost_configurations.py` (pair A: <!-- names -->) |
| Reviewers (pair C) | <!-- names and GitHub accounts --> |
| Commit before the review | <!-- short hash --> |
| Commit after the fixes | <!-- short hash --> |

## What we recomputed

The known subtotal of line 5, the 2-of-3 quorum of the day (120B, 20B, model of the day), at the prices of 2026-12-02. We recomputed it from the token counters of the trace lines, without using the script.

1. In `traces-td1.csv`, take the 20 rows of `openai/gpt-oss-120b` and the 20 rows of `openai/gpt-oss-20b` (`nature = real`). Sum `tokens_prompt` and `tokens_completion` for each model, and do not add `tokens_reasoning`.
2. Apply the prices of `td3/day-prices.csv`, lines 2 and 3: (input x input price + output x output price) / 1,000,000.
3. The 20 rows of the model of the day have no price, since there is no paid route for it. Check that the line shows N/A and a coverage of 40/60.
4. Check that correct + no answer + wrong = 20 on this line.

| Item | Value in `configurations-td3.csv` (line 5) | Value we recomputed | Equal? |
|---|---|---|---|
| Input / output tokens, gpt-oss-120b | | | |
| Input / output tokens, gpt-oss-20b | | | |
| Known subtotal (USD) | 0.011824 | | |
| Coverage | 40/60 | | |
| Correct / no answer / wrong | 20 / 0 / 0 | | |

## What we found

<!-- Each difference, even a rounding one, with its cause. If everything is equal, say which values were compared and how. -->

## What was fixed

<!-- The file and the commit of the fix, or "no fix needed" with the reason. -->
