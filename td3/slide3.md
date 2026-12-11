# Slide 3 — Recommended configuration: a figure shown to a customer

**Use case.** A revenue figure sent to a customer. **Cost of an error:** wrong information given to a customer, loss of trust; it is not corrected before it is seen. An abstention costs a human review, not a wrong answer.

**Configuration.** Routing rule + quorum check (`td2/C-routing/routing-rule.md`):

| Family | First model | Check |
|---|---|---|
| Period, product list | gpt-oss-20b | 2-of-3 quorum |
| Age on a date, age at the order | gpt-oss-120b / gpt-oss-20b | 3-of-5 quorum, abstention to human review |
| Any value 0 | | `COUNT(*)` of kept rows, then the reference query |

**Result on the 20 TD 1 questions:** 15 correct, 5 abstentions, **0 wrong** (best single model 20/0/0 without any check; 2-of-3 panel 15/4/1 with the wrong consensus C09).

**Cost, two columns** (`td3/configurations-td3.md`, Groq Developer prices of 2026-12-02):

| | API equivalent | Real spend |
|---|---|---|
| Chosen configuration | N/A — 60/90 calls priced, subtotal 0.0330 USD for 20 questions (Cohere, Dots: no billed route) | 0 (free plans, `td3/preuves-prix-depense.md`) |
| For comparison: routing without check | 0.000296 USD per question | 0 |

Annual cost of the chosen configuration: N/A. A known subtotal (60/90 calls priced) is not projected over a year (`td3/decision.md`). For comparison, the routing without check costs about 14 USD for 48,000 requests a year.

**What our work does not cover.** 20 questions and one run: no general error rate, no guarantee from the quorum. Human review of 25 % of requests (about 12,000 of 48,000 a year) is not costed and dominates the bill. Prices change (gpt-oss-120b: 0.15 / 0.60 in October, 0.33 / 0.71 on 2026-12-02).
