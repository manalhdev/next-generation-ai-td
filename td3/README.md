# TD 3 — Quantify and decide

Session of Friday 11 December 2026, sub-group 1. Statement: [enonce-td3-en.md](../enonce-td3-en.md). Session report: [reports/td3.md](../reports/td3.md).

## Rebuild the table (from the root of the repository, fresh clone, no key, no network)

```bash
python3 td3/cost_configurations.py
python3 td3/modified_case.py
```

The first script reads `traces-td1.csv`, `reference-td1.csv`, `questions-td1.json`, `skeleton-multi-llm-en.py` (our `vote_k_sur_n` of TD 2), `td3/day-prices.csv` and `td3/traces-day-model.csv`. It writes `td3/configurations-td3.csv` and `td3/configurations-td3.md` and prints the table.

The second one replays the modified case of the day (gpt-oss-120b withdrawn) with the same functions: every call to gpt-oss-120b is refused (HTTP 404), counted as an access failure at cost 0. It writes `td3/modified-case-table.csv` and prints the new table.

## Where each file is

| File | Content | Step |
|---|---|---|
| `td3/day-prices.csv` | dated prices of the day, as received (2 updated: gpt-oss-120b, gpt-oss-20b) | data of the day |
| `td3/traces-day-model.csv`, `td3/traces-day-model.jsonl` | 20 replayed rows of `inclusionai/ling-3.0-flash-sante:free`, as received | data of the day |
| `td3/cost_configurations.py` | computes the configuration table | 1 |
| `td3/configurations-td3.csv`, `td3/configurations-td3.md` | configuration table on the data of the day (8 configurations) | 1 |
| `td3/preuves-prix-depense.md` | price sources, real-spend evidence, counting of reasoning tokens | 1 |
| `td3/evidence/` | screenshots of the Groq Free plan (members A, B, D), dated 11/12/2026 | 1 |
| `td3/verification-couts.md`, `td3/verification-couts.xlsx` | two costs of the table recomputed by hand (Daiki4529) | 1 |
| `td3/decision.md` | use case, cost of an error, configurations compared, chosen configuration and its check | 2 |
| `td3/slide3.md` | text of slide 3 (recommended configuration) | 2 |
| `td3/slides/td3-slides.pdf` | the three slides (TD 1, TD 2, TD 3) and a title page, exported from Figma | 2 |
| `td3/analysis.md` | tipping point, Wilson intervals, limits | 3 |
| `td3/slide3-sources.md` | each figure of slide 3 linked to its evidence | 6 |
| `td3/review-A.md`, `td3/review-B.md`, `td3/review-C.md` | cross-review: C reviews A (one cost line), A reviews B (the decision), B reviews C (the tipping point) | 4 |
| `td3/review-A-2.md` | second check of pair A's table (gpt-oss-120b alone) by Marie (pair B), sent by message | 4 |
| `td3/modified-case.md`, `td3/modified-case-table.csv`, `td3/modified_case.py` | modified case of the day: gpt-oss-120b withdrawn, new table, new decision, difference explained | 5 |

Still to add (not in the repository at this commit):

| File | Step |
|---|---|
| `td3/review-C.md`: pair B recomputes the tipping point of pair C (the file already says what to recompute) | 4 |
| fixes asked by `td3/review-B.md` in `td3/decision.md`: cost of an error and of an abstention in USD, total cost per question | 2 |

## One call computed by hand (prices of the day, 2026-12-02)

Formula (Lecture 3, slide 23): `cost = (input tokens x input price + output tokens x output price) / 1,000,000`, prices in USD excl. tax per million tokens. Output tokens = `tokens_completion` (the reasoning tokens are already inside it on Groq, `td3/preuves-prix-depense.md` section 3).

- Trace line: `traces-td1.csv`, line 18 (the line where the record starts), `cell_id` `groq:openai/gpt-oss-120b:C09`, real call of 2026-10-21
- Model: `openai/gpt-oss-120b`, route Groq Developer, price line `td3/day-prices.csv` line 2 (0.33 in / 0.71 out, 2026-12-02, https://console.groq.com/docs/models)
- Tokens: input `632` (`tokens_prompt`), output `539` (`tokens_completion`; its 440 `tokens_reasoning` are already inside and are not added)
- Calculation: (`632` x 0.33 + `539` x 0.71) / 1,000,000 = 0.00020856 + 0.00038269 = `0.000591` USD

Check on the whole configuration line (same rule, totals of `configurations-td3.csv`):

- gpt-oss-120b alone: (12,814 x 0.33 + 4,997 x 0.71) / 1,000,000 = 0.00422862 + 0.00354787 = **0.007776 USD**, i.e. 0.000389 USD per question (÷ 20).
- gpt-oss-20b alone: (12,814 x 0.17 + 5,191 x 0.36) / 1,000,000 = 0.00217838 + 0.00186876 = **0.004047 USD**, i.e. 0.000202 USD per question.

## Conventions

- `N/A` = a price or a token counter is missing (Cohere, Dots, model of the day: no paid route of the exact same model). It is never replaced by 0. The known subtotal and the coverage are given beside it, and they are not the total.
- Real spend is a separate column, never added to the API equivalent.
- Replayed rows (model of the day, run of 2026-09-25) keep their pilot counters and are not consumption of the day.
- The cost per question is divided by the 20 questions asked.
