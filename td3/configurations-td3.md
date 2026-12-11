# TD 3 — Configuration table

Source: `python3 td3/cost_configurations.py`, run on `traces-td1.csv` (100 real calls of 21 October 2026, no retry). API equivalent = tokens x Groq Developer prices checked 2026-10-05 (`methode-cout-en.md`), in USD excl. tax. Real spend and API equivalent are separate columns. N/A = at least one call has no billed price of the exact same model (Cohere, Dots); the known subtotal and its coverage are given in `configurations-td3.csv`, and are not the total. Reasoning tokens are assumed to be included in `tokens_completion` (Groq) and are not added.

| Configuration | Correct / abstentions / wrong | Calls | Priced calls | API equivalent (20 q.) | Per question | Real spend |
|---|---|---|---|---|---|---|
| Single model: gpt-oss-20b (cheapest) | 19 / 0 / 1 | 20 | 20/20 | 0.002518 | 0.000126 | 0 (free plans, evidence) |
| Single model: gpt-oss-120b (best) | 20 / 0 / 0 | 20 | 20/20 | 0.004920 | 0.000246 | 0 (free plans, evidence) |
| 2-of-3 quorum (120B, Cohere, Qwen) | 15 / 4 / 1 | 60 | 40/60 | N/A (subtotal 0.026047) | N/A | 0 (free plans, evidence) |
| 3-of-5 quorum (five TD 1 models) | 15 / 5 / 0 | 100 | 60/100 | N/A (subtotal 0.028565) | N/A | 0 (free plans, evidence) |
| Routing rule, dashboard use (first model only) | 20 / 0 / 0 | 20 | 20/20 | 0.003806 | 0.000190 | 0 (free plans, evidence) |
| Routing rule, customer use (first model + quorum) | 15 / 5 / 0 | 90 | 60/90 | N/A (subtotal 0.028565) | N/A | 0 (free plans, evidence) |

