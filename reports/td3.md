# TD 3 report — Quantifying and deciding

Sub-group 1 · Session of Friday 11 December 2026 · Module *Trustworthy generative AI*

The commit handed in is the one recorded in Moodle (full hash). Everything below is limited to **this batch of twenty questions**.

## 1. Work attempted and completed

| Step | Deliverable | Status at this commit |
|---|---|---|
| Data of the day copied as received | [td3/day-prices.csv](../td3/day-prices.csv), [td3/traces-day-model.csv](../td3/traces-day-model.csv), [.jsonl](../td3/traces-day-model.jsonl) | done |
| 1 — Configuration table, prices of 2026-12-02 | [td3/configurations-td3.md](../td3/configurations-td3.md), [.csv](../td3/configurations-td3.csv), script [td3/cost_configurations.py](../td3/cost_configurations.py) | done: 8 configurations, coverage and two cost columns on every line |
| 1 — Price and spend evidence | [td3/preuves-prix-depense.md](../td3/preuves-prix-depense.md), [td3/evidence/](../td3/evidence/) | done: Groq Free plan screenshots of the accounts A, B and D (`8c23b31`) |
| 1 — One call by hand, costs checked by hand | [td3/README.md](../td3/README.md) (gpt-oss-120b on C09, `traces-td1.csv` line 18: 0.000591 USD), [td3/verification-couts.md](../td3/verification-couts.md) | done |
| 2 — Decision | [td3/decision.md](../td3/decision.md) | use case, configurations compared and chosen configuration done. Cost of an abstention A = 3.63 USD (one review of 5 minutes at 43.56 USD per hour: Eurostat euro-area labour cost 2025 at the ECB rate of the course) and cost of an error E = 20 x A = 72.60 USD, both written assumptions. Total cost per question for four configurations: the chosen one costs at least 0.91 USD, almost all of it human review; gpt-oss-120b alone is lower on this batch (0 errors in 20), and the check pays off if its true error rate is above about 1.25 %, which 20 questions cannot rule out ([td3/analysis.md](../td3/analysis.md)) |
| 2 — Three slides | [td3/slides/td3-slides.pdf](../td3/slides/td3-slides.pdf), text of slide 3 in [td3/slide3.md](../td3/slide3.md) | done: title page and the three slides, exported from Figma. Slide 1 gives the cause of the failures, the three invalid SQL apart, and the public index of each model |
| 3 — Tipping point, interval, limits | [td3/analysis.md](../td3/analysis.md) | done (`4dd57a2`): tipping point against the 2-of-3 panel and against gpt-oss-120b alone, Wilson intervals, decision read again at the upper bound, limits |
| 4 — Cross-review | [td3/review-A.md](../td3/review-A.md) (C reviews A), [td3/review-B.md](../td3/review-B.md) (A reviews B), [td3/review-C.md](../td3/review-C.md) (B reviews C) | review A done (`e9ffca4`): line 5 recomputed without the script, one rounding of this report fixed. Review B done by pair A (`297402f`): outcomes equal; the costs of an error and of an abstention in USD were missing in `td3/decision.md`; fixed by pair B (Axel) in `2221588`, with the total cost per question and the fallback sentence (to check by pair A in "What was fixed"). A second check of pair A's table, by Marie, is in [td3/review-A-2.md](../td3/review-A-2.md). Review C (pair B recomputes the tipping point of pair C): still to write. One independent check already exists ([td3/verification-couts.md](../td3/verification-couts.md)) |
| 5 — Modified case of the day | [td3/modified-case.md](../td3/modified-case.md), [table](../td3/modified-case-table.csv), script [td3/modified_case.py](../td3/modified_case.py) | done (`1ac2115`): gpt-oss-120b withdrawn; the recommendation moves to the 3-of-5 quorum (13 / 7 / 0) |
| 6 — Figures of slide 3 linked to evidence | [td3/slide3-sources.md](../td3/slide3-sources.md) | done |

Rebuild commands (from the root, fresh clone, no key, no network): `python3 td3/cost_configurations.py` for the table, `python3 td3/modified_case.py` for the modified case.

## 2. Results observed (configuration table, prices of 2026-12-02)

Source: [td3/configurations-td3.csv](../td3/configurations-td3.csv), produced by the command above.

| Configuration | Nature | Correct / no answer / wrong (of 20) | Calls | Coverage | API equivalent (USD excl. tax) | Per question | Real spend |
|---|---|---|---|---|---|---|---|
| gpt-oss-20b alone | real | 19 / 0 / 1 (C02) | 20 | 20/20 | 0.004047 | 0.000202 | 0 (Groq Free plan) |
| gpt-oss-120b alone | real | 20 / 0 / 0 | 20 | 20/20 | 0.007776 | 0.000389 | 0 (Groq Free plan) |
| Model of the day alone (ling-3.0-flash-sante) | replay | 18 / 0 / 2 (C18, C19) | 20 | 0/20 | N/A (no paid route) | N/A | N/A, replay |
| 2-of-3 quorum of TD 2 (120B, Cohere, Qwen) | real | 15 / 4 / 1 (C09) | 60 | 40/60 | N/A, subtotal 0.028903 | N/A | 0 |
| 2-of-3 quorum of the day (120B, 20B, day model) | real + replay | 20 / 0 / 0 | 60 | 40/60 | N/A, subtotal 0.011824 | N/A | 0 for the real calls; replay not counted |
| 3-of-5 quorum (five TD 1 models) | real | 15 / 5 / 0 | 100 | 60/100 | N/A, subtotal 0.032950 | N/A | 0 |
| Routing rule, dashboard use | real | 20 / 0 / 0 | 20 | 20/20 | 0.005921 | 0.000296 | 0 |
| Routing rule, customer use (first model + quorum) | real | 15 / 5 / 0 | 90 | 60/90 | N/A, subtotal 0.032950 | N/A | 0 |

The two updated prices: gpt-oss-120b went from 0.15 / 0.60 to **0.33 / 0.71** USD per million tokens (input / output), and gpt-oss-20b from 0.075 / 0.30 to **0.17 / 0.36**. On the same tokens, the cost of 120B alone rises from 0.004920 to 0.007776 USD (+58 %).

**Decision** ([td3/decision.md](../td3/decision.md)). The use case is a revenue figure shown to a customer. A wrong figure reaches the customer before anyone corrects it, and an abstention only sends the request to human review. The chosen configuration is the **routing rule with a quorum check**: gpt-oss-20b first, with a 2-of-3 quorum, on the period and product questions; a 3-of-5 quorum on the age questions; and a `COUNT(*)` check on any delivered value of 0. On the twenty questions it gives 15 correct, 5 with no answer and 0 wrong. The single models deliver silent wrong values (gpt-oss-20b on C02; the model of the day on C18 and C19), and the 2-of-3 panel of TD 2 delivered the wrong consensus on C09. Its API equivalent is N/A (60 of 90 calls priced, subtotal 0.032950 USD), and its real spend is 0.

## 3. Successes and failures, with their traces

**Successes**
- gpt-oss-120b alone: 20 of 20 correct (`traces-td1.csv`, model `openai/gpt-oss-120b`).
- The 2-of-3 quorum of the day (120B, 20B, model of the day) gives 20 correct, 0 with no answer and 0 wrong of 20. Its three members are never wrong on the same question: 20B only on C02, the model of the day only on C18 and C19.
- The 3-of-5 quorum and the customer routing give 0 wrong of 20. In exchange, 5 questions of 20 have no answer and go to human review.
- The table is rebuilt from the stored traces with no network call and no key. Two of its costs (120B alone, dashboard routing) were recomputed by hand by another member and match ([td3/verification-couts.md](../td3/verification-couts.md)).

**Failures of the model of the day** ([td3/traces-day-model.csv](../td3/traces-day-model.csv), replay of 2026-09-25)
- **C18** (age *at the time of the order*, May 2026): value 25290 instead of the reference 62480. The SQL keeps only the orders placed on the customer's birthday (`strftime('%m-%d', o.date) = strftime('%m-%d', c.birth_date)`) instead of the whole year when the customer is 25.
- **C19** (age *on the reference date* 2026-09-25, product d): value 0 instead of 1990. The SQL requires `birth_date` to be exactly `2026-09-25 − N years`, with N = 25, so it keeps only customers born exactly on 2001-09-25 instead of all those aged 25 on that date.
- Both failures are age questions. C19 is in family F2 (age on a reference date), like the other wrong answers of the table: gpt-oss-20b on C02 and the wrong consensus of the TD 2 quorum on C09. C18 is in family F2b (age at the time of the order), where no other configuration of the table is wrong.

**Failures of method found during the session, and their fixes**
- The first table on `main` (commit `ca6b6f9`) still used the kit prices of 05/10/2026. The hand check found 0.004920 instead of 0.007776 for 120B alone. Fixed in `874e3d9`: the prices of 2026-12-02 come from `td3/day-prices.csv`.
- The table had no line for the 2-of-3 quorum of the day (line 5 of the statement) and no coverage column. Both were added to `td3/cost_configurations.py` (`d0430db`), and the table was rerun (`5d2f83b`).

## 4. Observed causes and hypotheses

- **Observed**: every wrong answer of the batch is on an age question. **Hypothesis**: the definition "exactly 25 years old" leaves room for several plausible SQL readings (anniversary day vs. interval of one year), and the models pick different ones.
- **Observed**: the TD 2 quorum agreed on a wrong value on C09 (Cohere and Qwen both returned 0). **Hypothesis**: the two members shared the same wrong reading. A quorum lowers independent errors, not shared ones.
- **Observed**: all the paid routes of the table are Groq. Cohere, Dots and the model of the day have no paid route for the exact same model, so any configuration that calls them has an API equivalent of N/A, with a coverage below 100 %.

## 5. Uncertainty (95 % Wilson interval, n = 20)

| Frequency | Observed | 95 % interval |
|---|---|---|
| Wrong, chosen configuration (customer routing) | 0 of 20 | 0 % to 16.1 % |
| No answer, chosen configuration (customer routing) | 5 of 20 | 11.2 % to 46.9 % |
| Wrong, gpt-oss-120b alone | 0 of 20 | 0 % to 16.1 % |
| Wrong, gpt-oss-20b alone | 1 of 20 | 0.9 % to 23.6 % |
| Wrong, model of the day alone | 2 of 20 | 2.8 % to 30.1 % |
| No answer, 2-of-3 quorum of TD 2 | 4 of 20 | 8.1 % to 41.6 % |

0 wrong of 20 does not mean that the configuration never errs: the true rate of wrong answers can reach about 16 %. At the upper bound of no answers (46.9 %), close to half of the requests would go to human review.

## 6. Limitations

- The twenty questions are not independent (several variants of the same age question) and are not drawn from real traffic.
- The reference values exist only on this test bench. In production, a new question has no reference, so the error rate cannot be measured directly.
- The twenty rows of the model of the day are **replayed** (pilot run of 2026-09-25, `nature = replay`). They are not a consumption of the day, and their real spend is N/A.
- Twenty questions give no general error rate, no permanent ranking of the models and no error bound guaranteed by a quorum.
- The API equivalent is N/A for every configuration that calls Cohere, Dots or the model of the day. The known subtotals are not totals.
- The real spend of 0 USD on Groq relies on the Free plan of the keys used. The traces have an empty `cost_native`; the proof is the plan page of the accounts A, B and D in `td3/evidence/`, captured on 11 December 2026. These screenshots show the plan of that day, while the calls date from 21 October 2026.
- The cost of human review is not measured, although with 5 abstentions of 20 it weighs more than the API calls ([td3/decision.md](../td3/decision.md)).
- The routing rule was built on the same twenty questions it is evaluated on.
- The prices are those of 2026-12-02, and they can change again.

## 7. Contribution of each member

From the commit history of 11 December 2026 (`git log -- td3 reports/td3.md`):

| Member (GitHub) | Produced | Commits | Checked by |
|---|---|---|---|
| Manal Hassan (manalhdev) | data of the day in `td3/`, first version of the configuration table; analysis (tipping points, Wilson intervals, limits); review of pair A (line 5 recomputed without the script); decision file renamed and annual projection of a known subtotal removed; slides built in Figma and exported, slide 1 completed (cause of the failures, public index); modified case of the day. With AI assistance, declared in [prompts-ai-assistance.md](../prompts-ai-assistance.md) (entry of 2026-12-11) | `1919238`, `ca6b6f9`, `4dd57a2`, `e9ffca4`, `b743235`, `d48d088`, `a77a59a`, `1ac2115` | analysis: pair B, review C still to write |
| TasB (TazBrks) | costs at the prices of the day, model of the day, real-spend evidence with the Groq Free plan screenshots, dated correction of `td2/C-routing/routing-rule.md`; table rerun with the quorum of the day, one call by hand, sources of slide 3; quorum of the day added to the decision | `874e3d9`, `5d2f83b`, `e33101d`, `8c23b31` | Daiki4529, for two costs; manalhdev, review of pair A |
| Daiki4529 | costs of 120B alone and of the dashboard routing recomputed by hand | `961d51f` | |
| jul'ia | session report, `td3/README.md`, line 5 of the table and coverage column, README | `60872c4`, `41b47b2`, `d0430db`, `ef8eeda` | |
| ines729 (Ines) | decision and slide 3: use case, cost of an error, chosen configuration (`td3/decision.md`), text of slide 3 (`td3/slide3.md`), pushed from TasB's account; Groq Free plan screenshot of account B | `f6d311f`, `8c23b31` | |
| axel12334556 (Axel) | slide 1, the models compared (completed by manalhdev); Groq Free plan screenshot of account A; costs of an error and of an abstention in USD, total cost per question and fallback in `td3/decision.md` (fixes asked by review B); `td3/slide1-models.md` | `4d6f740`, `8c23b31`, `76ce447`, `2221588` | |
| Marieseka (Marie) | slide 2, the quorum and the wrong consensus C09; Groq Free plan screenshot of account D; second check of pair A's table, gpt-oss-120b alone ([td3/review-A-2.md](../td3/review-A-2.md), sent by message, committed by manalhdev) | `a77a59a`, `8c23b31` | |
| lorentejla (jul'ia) | `td1/crosscheck_lorentejla.py` (open item of TD 1); this report, `td3/README.md`, README; files of the cross-reviews; final commit and hand-in | `6f3ef40`, `ff91937`, `96df558` | |

Pairs of the session: A, costs (TasB, Daiki4529); B, decision and slides (ines729, axel12334556, Marieseka); C, analysis and report (manalhdev, lorentejla). Oral: assessment <!-- A/B/C -->.

## 8. Next steps

- Monitoring in production, where no reference value exists: keep the quorum on the age families and send every abstention to human review. Log the share of abstentions and disagreements per family, and audit a weekly sample by hand to estimate the error rate.
- Add a deterministic check for the age questions, for example recomputing the age with a single tested SQL function, and compare its result with the model's value.
- Measure the time of one human review, to put a cost on the abstentions.
- Build a larger set of questions drawn from real traffic before announcing any error rate.
- Look for a paid route of the exact same model for Cohere, Dots and the model of the day, so that the quorum costs are no longer N/A.

## Replayed or synthetic examples

- [td3/traces-day-model.csv](../td3/traces-day-model.csv) / `.jsonl`: 20 **replayed** rows (`nature = replay`, run of 2026-09-25, `cost_native` = 0, OpenRouter `:free`).
- The questions and the database of `questions-td1.json` / `reference-td1.csv` are the test bench of the course: the reference values exist only there.
- All the other rows of `traces-td1.csv` used here are real calls of 21 October 2026 (`nature = real`).
- [td3/modified-case.md](../td3/modified-case.md): the withdrawal of gpt-oss-120b is **simulated** on the stored traces. Every call to gpt-oss-120b is counted as refused (HTTP 404) at cost 0; no new call was made.
