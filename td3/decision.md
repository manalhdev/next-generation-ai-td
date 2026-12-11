# TD 3 — Use case, cost of an error, chosen configuration

Session of 11 December 2026, sub-group 1. Figures from [configurations-td3.md](configurations-td3.md) and [configurations-td3.csv](configurations-td3.csv) (`python3 td3/cost_configurations.py`, run on `traces-td1.csv`: 100 real calls of 21 October 2026, no retry). API equivalent at the Groq Developer prices of 2026-12-02 ([day-prices.csv](day-prices.csv)); real spend from [preuves-prix-depense.md](preuves-prix-depense.md). Twenty questions and one run at temperature 0 are an observation of this exercise, not a general error rate, a permanent ranking or a guarantee given by a quorum.

## Use case: a revenue figure shown to a customer

The assistant answers a customer, for example a partner shop asking for its revenue over a period. The figure leaves the company and is read as a fact.

**Cost of an error.** A wrong figure is wrong information given to a customer: loss of trust, a support ticket, possibly a commercial dispute. Unlike on an internal dashboard, it is not corrected before it is seen. An abstention is cheaper: the request goes to human review and the customer waits.

So the configuration must deliver **no silent wrong value**, even at the price of abstentions.

## The configurations compared

| Configuration | Correct / abstentions / wrong | Calls | API equivalent, 20 questions (2026-12-02) | Per question | Real spend |
|---|---|---|---|---|---|
| gpt-oss-20b alone (cheapest) | 19 / 0 / 1 (C02) | 20 | 0.004047 USD | 0.000202 USD | 0 |
| gpt-oss-120b alone (best) | 20 / 0 / 0 | 20 | 0.007776 USD | 0.000389 USD | 0 |
| 2-of-3 quorum (120B, Cohere, Qwen) | 15 / 4 / 1 (C09) | 60 | N/A: 40/60 calls priced, subtotal 0.028903 USD | N/A | 0 |
| 2-of-3 quorum of the day (120B, 20B, model of the day) | 20 / 0 / 0 | 60 | N/A: 40/60 calls priced, subtotal 0.011824 USD | N/A | 0 for the 40 real calls; the 20 replayed rows are not consumption of the day |
| 3-of-5 quorum (five models) | 15 / 5 / 0 | 100 | N/A: 60/100 calls priced, subtotal 0.032950 USD | N/A | 0 |
| Routing rule, dashboard use (first model only) | 20 / 0 / 0 | 20 | 0.005921 USD | 0.000296 USD | 0 |
| **Routing rule, customer use (first model + quorum)** | **15 / 5 / 0** | **90** | **N/A: 60/90 calls priced, subtotal 0.032950 USD** | **N/A** | **0** |
| Model of the day alone, ling-3.0-flash-sante (replay) | 18 / 0 / 2 (C18, C19) | 20 | N/A: no billed route | N/A | N/A, replayed rows |

Real spend 0: OpenRouter `:free` routes report `cost_native` 0 on all 40 rows; Groq Free plan for the three Groq models (the empty `cost_native` fields stay empty). Cohere, Dots and the model of the day have no billed route of the exact same model, so every configuration that calls them has an N/A total. The kit prices of 2026-10-05 give lower figures for the same tokens (for example 0.003806 USD for the dashboard routing) and the same order between configurations.

## Chosen configuration: routing rule with quorum check

From `td2/C-routing/routing-rule.md`, customer column:

| Family | TD 1 cells | First model | Check | Result on the 20 questions |
|---|---|---|---|---|
| F1 period, F3 product list | C01, C03, C04, C05, C06, C07, C12, C13, C14, C20 | gpt-oss-20b | 2-of-3 quorum | 10 correct |
| F2 age on a date (and combinations) | C02, C08, C09, C11, C15, C16, C17, C19 | gpt-oss-120b | 3-of-5 quorum | 4 correct, 4 abstentions (C02, C09, C15, C17) |
| F2b age at the order | C10, C18 | gpt-oss-20b | 3-of-5 quorum | 1 correct, 1 abstention (C10) |

Plus, for any delivered value of 0: `COUNT(*)` of the rows kept by the filter, then the reference query if no row is kept. This is a local read-only query, with no model call and no API cost.

**Why this one, figure by figure:**

1. **Single models deliver silent wrong values.** gpt-oss-20b returned 0 on C02 instead of 590320: the query ran and the value looked plausible (`model-question-comparison-en.csv`, row C02 / gpt-oss-20b). Shown to a customer, nothing would have stopped it. The model of the day, replayed, also returns two wrong values (C18, C19).
2. **gpt-oss-120b alone was 20/20, on one run of 20 questions.** Without a check, its first silent error reaches the customer. Its 20/20 is not a guarantee.
3. **The 2-of-3 panel is not enough on age questions.** On C09, Cohere and Qwen both returned 0 (reference 487980): the panel delivered a wrong consensus (`td2/B-consensus/`). The chosen configuration uses 3-of-5 on F2 and F2b, which abstained on C09.
4. **The chosen configuration delivered 0 wrong values out of 20.** Its 5 abstentions go to human review instead of reaching the customer.
5. **The 2-of-3 quorum of the day is not chosen, although it has 20 / 0 / 0.** Its third member, the model of the day, is judged on 20 replayed pilot rows of 2026-09-25 (`td3/traces-day-model.csv`, `nature = replay`), not on calls of the day, and on its own it is wrong on C18 and C19. Its cost is N/A (no billed route). A decision for customer figures is not based on a member that has never been called on the day; the quorum of the day stays a candidate to measure with real calls.

**What it costs.** The API-equivalent total is N/A, because Cohere and Dots have no billed price. The priced part (20B, 120B, Qwen) is 0.032950 USD for the 20 questions, 60 of 90 calls: about 5.6 times the dashboard routing (0.005921 USD). Qwen alone accounts for 0.021126 USD of it (4.00 USD per million output tokens), because it sits in both quorums.

## Annual projection, under a written assumption

Volume, course hypothesis: 20 people x 10 requests a day x 20 working days x 12 months = 48,000 requests a year.

| Configuration | Cost per question | Annual API equivalent |
|---|---|---|
| Routing rule, dashboard use | 0.000296 USD | about 14 USD |
| Routing rule, customer use | N/A (60/90 calls priced) | N/A: a known subtotal is not projected over a year |

The customer configuration has no annual figure: its cost of calls is N/A, because Cohere and Dots have no billed route of the exact same model, and a known subtotal is not the cost of the configuration (assignment, Step 1).

**The real cost is human review.** With 5 abstentions out of 20 (25 %), the customer configuration would send about 12,000 requests a year to a person. Even at a few minutes each, that review costs far more than the API calls. This is the main limit of the choice, and the reason to keep the quorum to the families where TD 1 shows errors.

## Limitations

- Twenty questions, one run at temperature 0: an observation, not an error rate. A new run could change the values, the quorum decisions and the abstentions.
- Prices of 2026-12-02; the catalogue changes (gpt-oss-120b went from 0.15 / 0.60 to 0.33 / 0.71 since October). No context cache, no tools, no volume discount.
- Reasoning tokens are inside `tokens_completion` on Groq (`preuves-prix-depense.md`, section 3) and are not added.
- The cost of human review is not quantified: no measured time per review.
- The routing rule was built on the same 20 questions it is evaluated on: it is a hypothesis for this batch.
- The model of the day is evaluated on replayed pilot rows of 2026-09-25, not on calls of the day.
