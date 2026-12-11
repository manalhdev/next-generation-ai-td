# TD 3 — Configuration table

Source: `python3 td3/cost_configurations.py`, run on `traces-td1.csv` (100 real calls of 21 October 2026, no retry) and `td3/traces-day-model.csv` (model of the day, replayed pilot rows). API equivalent in USD excl. tax: tokens x Groq Developer prices of 2026-12-02 (`td3/day-prices.csv`); the kit prices of 2026-10-05 are given for comparison. Real spend is a separate column (`td3/preuves-prix-depense.md`). N/A = at least one call has no billed price of the exact same model (Cohere, Dots, model of the day); the known subtotal and its coverage are in `configurations-td3.csv`, and are not the total. Reasoning tokens are inside `tokens_completion` (Groq) and are not added.

| Configuration | Correct / abstentions / wrong | Calls | Coverage | API equivalent, prices 2026-12-02 | Per question | API equivalent, kit prices 2026-10-05 | Real spend |
|---|---|---|---|---|---|---|---|
| Single model: gpt-oss-20b (cheapest) | 19 / 0 / 1 | 20 | 20/20 | 0.004047 | 0.000202 | 0.002518 | 0 |
| Single model: gpt-oss-120b (best) | 20 / 0 / 0 | 20 | 20/20 | 0.007776 | 0.000389 | 0.004920 | 0 |
| 2-of-3 quorum (120B, Cohere, Qwen) | 15 / 4 / 1 | 60 | 40/60 | N/A (subtotal 0.028903) | N/A | N/A (subtotal 0.026047) | 0 |
| 2-of-3 quorum of the day (120B, 20B, model of the day) | 20 / 0 / 0 | 60 | 40/60 | N/A (subtotal 0.011824) | N/A | N/A (subtotal 0.007439) | 0 (real calls); replay not counted |
| 3-of-5 quorum (five TD 1 models) | 15 / 5 / 0 | 100 | 60/100 | N/A (subtotal 0.032950) | N/A | N/A (subtotal 0.028565) | 0 |
| Routing rule, dashboard use (first model only) | 20 / 0 / 0 | 20 | 20/20 | 0.005921 | 0.000296 | 0.003806 | 0 |
| Routing rule, customer use (first model + quorum) | 15 / 5 / 0 | 90 | 60/90 | N/A (subtotal 0.032950) | N/A | N/A (subtotal 0.028565) | 0 |
| Model of the day alone: ling-3.0-flash-sante (replay) | 18 / 0 / 2 | 20 | 0/20 | N/A (no billed route) | N/A | N/A (no billed route) | N/A, replay |
