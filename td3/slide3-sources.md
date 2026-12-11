# Slide 3 — Where each figure comes from

Tasnim (TasB), 11 December 2026. Every figure of slide 3 ([slide3.md](slide3.md)) with the file and line that show it. `configurations-td3.csv` is produced by `python3 td3/cost_configurations.py`; its line numbers count the header as line 1.

## Use case and configuration

| Figure on the slide | Value | Source | Where exactly |
|---|---|---|---|
| Use case, cost of an error, cost of an abstention | figure shown to a customer | [decision.md](decision.md) | section "Use case" |
| First model per family | 20B on period and product list, 120B on age on a date, 20B on age at the order | [../td2/C-routing/routing-rule.md](../td2/C-routing/routing-rule.md) | table "The rule", column "First model" |
| Check per family | 2-of-3 on period and product list, 3-of-5 on age | same | table "The rule", column "Customer" |
| Check of a value 0 | row count, then reference query | same | paragraph "A value of 0" |

## Results on the 20 questions

| Figure on the slide | Value | Source | Where exactly |
|---|---|---|---|
| Chosen configuration | 15 correct / 5 abstentions / 0 wrong | [configurations-td3.csv](configurations-td3.csv) | line 8, columns `correct`, `abstentions`, `incorrect` |
| The 5 abstentions | C02, C09, C15, C17 (age on a date), C10 (age at the order) | [../td2/C-routing/vote-td2.md](../td2/C-routing/vote-td2.md) | column "3-of-5 quorum", lines of C02, C09, C10, C15, C17 |
| Best single model, gpt-oss-120b | 20 / 0 / 0 | [configurations-td3.csv](configurations-td3.csv) | line 3 |
| 2-of-3 panel | 15 / 4 / 1 | [configurations-td3.csv](configurations-td3.csv) | line 4, `wrong_cases` = C09 |
| C09, wrong consensus | reference 487980; Cohere 0, Qwen 0 | [../model-question-comparison-en.csv](../model-question-comparison-en.csv) | lines 10 (120B), 50 (Cohere), 70 (Qwen); [../td2/C-routing/vote-td2.md](../td2/C-routing/vote-td2.md), line 15 |

## Cost, two columns

| Figure on the slide | Value | Source | Where exactly |
|---|---|---|---|
| API equivalent of the chosen configuration | N/A | [configurations-td3.csv](configurations-td3.csv) | line 8, `api_day_usd` |
| Coverage | 60/90 calls priced | same | line 8, `api_day_known_subtotal` |
| Known subtotal | 0.032950 USD for 20 questions (slide: 0.0330) | same | line 8, `api_day_known_subtotal` |
| Why N/A | Cohere and Dots have no billed route of the exact same model | [preuves-prix-depense.md](preuves-prix-depense.md) | section 1, lines Cohere and Dots |
| Routing without check | 0.000296 USD per question | [configurations-td3.csv](configurations-td3.csv) | line 7, `api_day_usd_per_question` |
| Real spend | 0 | [preuves-prix-depense.md](preuves-prix-depense.md) | section 2: `cost_native` 0 on the 40 OpenRouter rows; Groq Free plan, screenshots in `td3/evidence/` |
| Prices used | Groq Developer, 2026-12-02 | [day-prices.csv](day-prices.csv) | lines 2 to 4 |
| One call checked by hand | 0.000591 USD (120B on C09) | [README.md](README.md) | section "One call computed by hand" |
| Two totals checked by hand | 0.007776 USD (120B alone), 0.005921 USD (routing) | [verification-couts.md](verification-couts.md) | section "Comparison" (Jonas) |

## Tipping point and interval

| Figure on the slide | Value | Calculation | Source |
|---|---|---|---|
| Tipping point against the 2-of-3 panel | an error must cost more than one human review, plus 0.004 USD | E* = A + (0.032950 - 0.028903) = A + 0.004047 USD, plus the 10 unpriced Dots calls | [analysis.md](analysis.md), section 1.1; [configurations-td3.csv](configurations-td3.csv), lines 4 and 8 |
| 95 % interval of the wrong answers, 0 of 20 | 0 % to 16.1 % | Wilson, n = 20, z = 1.96 | [analysis.md](analysis.md), section 2 |
| Reading at the upper bound | the check pays off if an error costs more than 1.55 reviews | 0.161 x E > 0.25 x A, so E > 1.55 x A | [analysis.md](analysis.md), section 2 |

## Annual projection and limits

| Figure on the slide | Value | Calculation | Source |
|---|---|---|---|
| Volume | 48,000 requests a year | 20 people x 10 requests x 20 days x 12 months | [../methode-cout-en.md](../methode-cout-en.md), step 5 |
| Share sent to human review | 25 % | 5 abstentions / 20 questions | [configurations-td3.csv](configurations-td3.csv), line 8 |
| Requests sent to review a year | about 12,000 | 25 % x 48,000 | [decision.md](decision.md) |
| Price change of gpt-oss-120b | 0.15 / 0.60, then 0.33 / 0.71 USD per million tokens | kit of 2026-10-05, then 2026-12-02 | [day-prices.csv](day-prices.csv), line 2 |

The 12,000 reviews are a calculation under the stated volume assumption, not a measurement. No annual API figure is given for the chosen configuration: its cost of calls is N/A, and a known subtotal is not projected over a year.
