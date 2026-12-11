# TD 3 report — Quantifying and deciding

Sub-group 1 · Session of Friday 11 December 2026 · Module *Trustworthy generative AI*

Handed-in commit: `<full hash>` (tag `td3-final`). Everything below is limited to **this batch of twenty questions**.

> Lines marked `<!-- TO FILL -->` depend on files of the repository (decision, modified case, oral) and must be completed with their real values before the final commit.

## 1. Work attempted and completed

| Step | Deliverable | Status |
|---|---|---|
| Data of the day copied as received | [td3/day-prices.csv](../td3/day-prices.csv), [td3/traces-day-model.csv](../td3/traces-day-model.csv) | done |
| 1 — Configuration table, prices of 2026-12-02 | [td3/configurations-td3.md](../td3/configurations-td3.md), [.csv](../td3/configurations-td3.csv), script [td3/cost_configurations.py](../td3/cost_configurations.py) | done |
| 1 — Price and spend evidence | [td3/preuves-prix-depense.md](../td3/preuves-prix-depense.md) | done; Groq plan screenshots in `td3/evidence/` <!-- TO FILL: done / missing --> |
| 1 — One call by hand | [td3/README.md](../td3/README.md#one-call-computed-by-hand-prices-of-the-day-2026-12-02) | <!-- TO FILL --> |
| 2 — Decision + 3 slides | [td3/decision.md](../td3/decision.md), slides <!-- path --> | <!-- TO FILL --> |
| 3 — Tipping point, intervals, limits | [td3/analysis.md](../td3/analysis.md) | <!-- TO FILL --> |
| 4 — Cross-review | [review-A](../td3/review-A.md), [review-B](../td3/review-B.md), [review-C](../td3/review-C.md); commits `<before>` / `<after>` | <!-- TO FILL --> |
| 5 — Modified case of the day | [td3/modified-case.md](../td3/modified-case.md) | <!-- TO FILL --> |
| 6 — Figures of slide 3 linked to evidence | [td3/slide3-sources.md](../td3/slide3-sources.md) | <!-- TO FILL --> |

Rebuild command (from the root, fresh clone): `python3 td3/cost_configurations.py`.

## 2. Results observed (configuration table, prices of 2026-12-02)

Source: `td3/configurations-td3.csv`, produced by the command above.

| Configuration | Nature | Correct / no answer / wrong (of 20) | Calls | API equivalent (USD excl. tax) | Per question | Real spend |
|---|---|---|---|---|---|---|
| gpt-oss-20b alone | real | 19 / 0 / 1 (C02) | 20 | 0.004047 | 0.000202 | 0 (Groq Free plan) |
| gpt-oss-120b alone | real | 20 / 0 / 0 | 20 | 0.007776 | 0.000389 | 0 (Groq Free plan) |
| Model of the day alone (ling-3.0-flash-sante, replay) | replay | 18 / 0 / 2 (C18, C19) | 20 | N/A (no paid route) | N/A | N/A, replay |
| 2-of-3 quorum of TD 2 (120B, Cohere, Qwen) | real | 15 / 4 / 1 (C09) | 60 | N/A, subtotal 0.028903 (40/60 calls priced) | N/A | 0 |
| 2-of-3 quorum of the day (120B, 20B, day model) | real + replay | 20 / 0 / 0 (to confirm with the script) | 60 | N/A, subtotal 0.011823 (40/60 calls priced) | N/A | 0 for the real calls; replay not counted |
| 3-of-5 quorum (five TD 1 models) | real | 15 / 5 / 0 | 100 | N/A, subtotal 0.032950 (60/100) | N/A | 0 |
| Routing rule, dashboard use | real | 20 / 0 / 0 | 20 | 0.005921 | 0.000296 | 0 |
| Routing rule, customer use (first model + quorum) | real | 15 / 5 / 0 | 90 | N/A, subtotal 0.032950 (60/90) | N/A | 0 |

The two updated prices: gpt-oss-120b went from 0.15 / 0.60 to **0.33 / 0.71** USD per million tokens (input / output), and gpt-oss-20b from 0.075 / 0.30 to **0.17 / 0.36**. The cost of 120B alone rises from 0.004920 to 0.007776 USD (+58 %) on the same tokens.

Decision: <!-- TO FILL from td3/decision.md: use case, cost of an error and of an abstention with their origin, total cost per question of 3 configurations, recommended configuration and its check. -->

Modified case of the day: <!-- TO FILL from td3/modified-case.md: the fact that changes, the lines that change, whether the recommendation changes, cost of the fact per question. -->

## 3. Successes and failures, with their traces

**Successes**
- gpt-oss-120b alone: 20 of 20 correct (`traces-td1.csv`, model `openai/gpt-oss-120b`).
- The 3-of-5 quorum and the customer routing gave 0 wrong of 20; their price is 5 questions with no answer of 20, which go to human review.
- The table is rebuilt from the stored traces with no network call and no key.

**Failures of the model of the day** (`td3/traces-day-model.csv`, replay of 2026-09-25)
- **C18** (age *at the time of the order*, May 2026): value 25290 instead of the reference 62480. The SQL keeps only the orders placed on the customer's birthday (`strftime('%m-%d', o.date) = strftime('%m-%d', c.birth_date)`) instead of the whole year when the customer is 25.
- **C19** (age *on the reference date* 2026-09-25, product d): value 0 instead of 1990. The SQL requires `birth_date` to be exactly `2026-09-25 − N years`, with N = 25, so it keeps only customers born exactly on 2001-09-25 instead of all those aged 25 on that date.
- Both failures are age questions. C19 is in family F2 (age on a reference date), like the other wrong answers of the table: gpt-oss-20b on C02 and the wrong consensus of the TD 2 quorum on C09. C18 is in family F2b (age at the time of the order), where no other configuration of the table is wrong.

**Failures of method found during the session** <!-- TO FILL: findings of the cross-review, e.g. a missing configuration line or a missing coverage column, and their fix. -->

## 4. Observed causes and hypotheses

- **Observed**: every wrong answer of the batch is on an age question. **Hypothesis**: the definition "exactly 25 years old" leaves room for several plausible SQL readings (anniversary day vs. interval of one year), and the models pick different ones.
- **Observed**: the TD 2 quorum agreed on a wrong value on C09. **Hypothesis**: two members shared the same wrong reading. A quorum lowers independent errors, not shared ones.
- **Observed**: all the paid routes of the table are Groq. Cohere, Dots and the model of the day have no paid route for the exact same model, so any configuration that calls them has an API equivalent of N/A, with coverage < 100 %.

## 5. Uncertainty (95 % Wilson interval, n = 20)

| Frequency | Observed | 95 % interval |
|---|---|---|
| Wrong, gpt-oss-120b alone | 0 of 20 | 0 % to 16.1 % |
| Wrong, gpt-oss-20b alone | 1 of 20 | 0.9 % to 23.6 % |
| Wrong, model of the day alone | 2 of 20 | 2.8 % to 30.1 % |
| No answer, 2-of-3 quorum of TD 2 | 4 of 20 | 8.1 % to 41.6 % |
| No answer, 3-of-5 quorum / customer routing | 5 of 20 | 11.2 % to 46.9 % |

Reading at the upper bound and tipping point: <!-- TO FILL from td3/analysis.md -->

## 6. Limitations

- The twenty questions are not independent (several variants of the same age question) and are not drawn from real traffic.
- The reference values exist only on this test bench. In production, a new question has no reference, so the error rate cannot be measured directly.
- The twenty rows of the model of the day are **replayed** (pilot run of 2026-09-25, `nature = replay`). They are not a consumption of the day, and their real spend is N/A.
- Twenty questions give no general error rate, no permanent ranking of the models and no error bound guaranteed by a quorum.
- The API equivalent is N/A for every configuration that calls Cohere, Dots or the model of the day. The known subtotals are not totals and are not projected over a year.
- The real spend of 0 USD on Groq relies on the Free plan of the keys used. The traces have an empty `cost_native`, and the only proof is the account screenshots in `td3/evidence/`. Without them, this spend is N/A, not 0.
- The prices are those of 2026-12-02, and they can change again.

## 7. Contribution of each member

<!-- TO FILL: names, and for each member what was produced AND what was checked by someone else. -->

| Member | Pair | Produced | Checked (by whom) |
|---|---|---|---|
| Manal Hassan | <!-- --> | `td3/day-prices.csv` (data of the day, 11/12/2026) | |
| | A — costs | configuration table, script, price evidence | review by pair C (`td3/review-C.md`) |
| | B — outcomes, decision | outcomes, `td3/decision.md`, slides | review by pair A (`td3/review-A.md`) |
| | C — analysis | `td3/analysis.md`, `td3/slide3-sources.md` | review by pair B (`td3/review-B.md`) |

Oral: assessment <!-- A/B/C -->, <!-- time -->.

## 8. Next steps

- Monitoring in production with no reference value: keep the quorum on the age families and send every abstention to human review. Log the share of abstentions and disagreements per family, and audit a weekly sample by hand to estimate the error rate.
- Add a deterministic check for the age questions, for example recomputing the age with a single tested SQL function, and compare its result with the model's value.
- Build a larger set of questions drawn from real traffic before announcing any error rate.
- Look for a paid route of the exact same model for Cohere, Dots and the model of the day, so that the quorum costs are no longer N/A.

## Replayed or synthetic examples

- `td3/traces-day-model.csv` / `.jsonl`: 20 **replayed** rows (`nature = replay`, run of 2026-09-25, `cost_native` = 0, OpenRouter `:free`).
- The questions and the database of `questions-td1.json` / `reference-td1.csv` are the test bench of the course: the reference values exist only there.
- All the other rows of `traces-td1.csv` used here are real calls of 21 October 2026 (`nature = real`).
