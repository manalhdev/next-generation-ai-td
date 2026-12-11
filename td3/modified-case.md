# TD 3 — Modified case of the day: gpt-oss-120b withdrawn

Session of 11 December 2026, sub-group 1, step 5 (Manal Hassan). Fact of the day ([modified-case-en](https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/td3-day/index.html)): the provider withdrew `openai/gpt-oss-120b`. Every call to this model is refused before any answer: HTTP 404, no value, no token counter. No other route serves this exact model; prices and other models do not change.

## 1. The new table

[modified-case-table.csv](modified-case-table.csv), rebuilt from the root of the repository with `python3 td3/modified_case.py` (same traces, prices, `vote_k_sur_n` and columns as [configurations-td3.csv](configurations-td3.csv), plus `access_failures`). The first table is kept as it was at the commit of 15:30.

Rules applied: a refused call stays in the calls and goes into `access_failures`; it has no tokens, is not in `known_usage_attempts` and costs 0, its HTTP 404 being the proof. A quorum keeps its panel and its threshold, and the withdrawn member stays in n without a vote. The routing rule keeps its text ([routing-rule.md](../td2/C-routing/routing-rule.md)): on F2 its first model is gpt-oss-120b, and when it is unavailable the rule says "wait for the refill, else the paid route of the same model, else abstain"; no route serves the model any more, so the question has no answer today, and only the refused call is counted.

| Configuration | Right / no answer / wrong (of 20) | Calls | Refused (404) | Coverage | API equivalent, prices of 2026-12-02 | Per question |
|---|---|---|---|---|---|---|
| gpt-oss-20b alone | 19 / 0 / 1 (C02) | 20 | 0 | 20/20 | 0.004047 USD | 0.000202 USD |
| gpt-oss-120b alone | 0 / 20 / 0 | 20 | 20 | 0/0 | 0 (every call refused) | 0 |
| 2-of-3 quorum of TD 2 (120B, Cohere, Qwen) | 11 / 8 / 1 (C09) | 60 | 20 | 20/40 | N/A, subtotal 0.021126 USD | N/A |
| 2-of-3 quorum of the day (120B, 20B, model of the day) | 17 / 3 / 0 | 60 | 20 | 20/40 | N/A, subtotal 0.004047 USD | N/A |
| 3-of-5 quorum (five TD 1 models) | 13 / 7 / 0 | 100 | 20 | 40/80 | N/A, subtotal 0.025174 USD | N/A |
| Routing rule, dashboard use | 12 / 8 / 0 | 20 | 8 | 12/12 | 0.001953 USD | 0.000098 USD |
| Routing rule, customer use | 10 / 10 / 0 | 58 | 20 | 24/38 | N/A, subtotal 0.013406 USD | N/A |
| Model of the day alone (replay) | 18 / 0 / 2 (C18, C19) | 20 | 0 | 0/20 | N/A (no billed route) | N/A |

## 2. The new decision

The use case, the cost of an error E and the cost of an abstention A are those of [decision.md](decision.md): a revenue figure shown to a customer; an error reaches the customer, an abstention goes to a human review, so E > A. Total cost per question = cost of the calls + (wrong / 20) x E + (no answer / 20) x A.

| Configuration (new table) | Calls per question | Errors | No answer | Total per question |
|---|---|---|---|---|
| 3-of-5 quorum | N/A (priced part 0.001259 USD) | 0 x E | 7/20 x A = 0.35 x A | N/A |
| Routing rule, customer use | N/A (priced part 0.000670 USD) | 0 x E | 10/20 x A = 0.50 x A | N/A |
| 2-of-3 quorum of TD 2 | N/A (priced part 0.001056 USD) | 1/20 x E = 0.05 x E | 8/20 x A = 0.40 x A | N/A |
| 2-of-3 quorum of the day | N/A (priced part 0.000202 USD) | 0 x E | 3/20 x A = 0.15 x A | N/A |
| gpt-oss-20b alone | 0.000202 USD | 1/20 x E = 0.05 x E | 0 | 0.000202 USD + 0.05 x E |

**Recommendation: the 3-of-5 quorum of the five TD 1 models** (k = 3 of n = 5; the withdrawn gpt-oss-120b stays in n without a vote). **Check:** a question with no majority goes to human review, and a delivered value of 0 needs a `COUNT(*)` of the filtered rows, then the reference query if no row is kept.

- gpt-oss-20b alone has no check and delivered a silent wrong value (C02): not acceptable for a figure shown to a customer.
- The 2-of-3 quorum of the day has the fewest questions with no answer, but its lines of the model of the day are replayed pilot rows, and `day-prices.csv` records that no endpoint serves this model on 2026-12-02: it cannot be called today.
- Among the configurations with a check that can be called today, the 3-of-5 quorum has 0 wrong answers and the fewest questions with no answer: 7, against 10 for the routing rule and 8 (plus the wrong consensus of C09) for the 2-of-3 quorum of TD 2. Its priced calls cost 0.000589 USD more per question than those of the routing rule; it saves 0.15 x A of human review per question, more than this difference as soon as one review costs more than 0.004 USD.

## 3. The difference explained

| Line | What changes |
|---|---|
| 1. gpt-oss-20b alone | Nothing: the line never calls gpt-oss-120b. |
| 2. gpt-oss-120b alone | The 20 calls are refused: 20 access failures, no known usage, coverage 0/0, cost 0. Right / no answer / wrong goes from 20 / 0 / 0 to 0 / 20 / 0; the API equivalent from 0.007776 USD to 0. |
| 3. Model of the day alone | Nothing: the line never calls gpt-oss-120b. |
| 4. 2-of-3 quorum of TD 2 | gpt-oss-120b stays in n without a vote, so a question has an answer only when Cohere and Qwen agree. 15 / 4 / 1 becomes 11 / 8 / 1: C02, C06, C08 and C11 lose their answer; C09 stays wrong, Cohere and Qwen both returning 0. 20 access failures; coverage 40/60 becomes 20/40; known subtotal 0.028903 becomes 0.021126 USD. |
| 5. 2-of-3 quorum of the day | An answer only when gpt-oss-20b and the model of the day agree. 20 / 0 / 0 becomes 17 / 3 / 0 (C02, C18, C19 lose their answer). 20 access failures; coverage 20/40; known subtotal 0.011824 becomes 0.004047 USD. |
| 6. Routing rule, dashboard use | F1, F3 and F2b keep gpt-oss-20b. On the 8 F2 questions the first model is refused and the rule gives no answer today. 20 / 0 / 0 becomes 12 / 8 / 0; 8 access failures; API equivalent 0.005921 becomes 0.001953 USD, 0.000098 USD per question. |
| 6. Routing rule, customer use | F1 and F3 keep gpt-oss-20b and the 2-of-3 check without the vote of gpt-oss-120b: C06 loses its answer (Cohere 0, Qwen invalid SQL). F2: no answer on its 8 questions. F2b: the 3-of-5 check without gpt-oss-120b, C10 without answer, C18 right. 15 / 5 / 0 becomes 10 / 10 / 0; calls 90 become 58, because only the refused call is counted on F2; 20 access failures; coverage 60/90 becomes 24/38; known subtotal 0.032950 becomes 0.013406 USD. |
| 3-of-5 quorum (added line) | k = 3 with four voters: 15 / 5 / 0 becomes 13 / 7 / 0 (C08 and C19 lose their answer). 20 access failures; coverage 60/100 becomes 40/80; known subtotal 0.032950 becomes 0.025174 USD. |

**The recommendation changes:** from the routing rule, customer use, to the 3-of-5 quorum. In the first table both gave 15 / 5 / 0 with the same priced part. The withdrawal separates them: the text of the routing rule abstains on every F2 question when gpt-oss-120b is unavailable, while the 3-of-5 quorum still decides with four voters.

**What the withdrawal costs per question for our use case:** the total cost per question of the new recommendation less that of the first one is (c_new - c_first) + (7/20 - 5/20) x A = (c_new - c_first) + 0.10 x A. The cost of the calls of both is N/A, Cohere and Dots having no billed route; their priced parts go from 0.001648 to 0.001259 USD per question (-0.000389 USD, the refused calls costing 0). The withdrawal therefore costs two more human reviews per twenty questions, 0.10 x A per question, and the cost of the calls stays N/A.

## 4. Limits

- The fact is applied to the stored traces: no call was made today, and the refused calls are modelled from the fact of the day.
- Twenty questions; the differences above (2 or 3 questions with no answer) are within the uncertainty of [analysis.md](analysis.md).
- The real spend of the Groq calls rests on the Free plan screenshots announced in `td3/evidence/`; without them it is N/A.
