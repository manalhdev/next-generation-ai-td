# TD 3 — Analysis: tipping point, uncertainty, limits

Session of 11 December 2026, sub-group 1, step 3 (Manal Hassan). Figures read in [configurations-td3.csv](configurations-td3.csv) (`python3 td3/cost_configurations.py`, API equivalent at the prices of 2026-12-02, [day-prices.csv](day-prices.csv)) and [decision.md](decision.md) (use case: a revenue figure shown to a customer; chosen configuration: routing rule, customer use).

Notation, per question: E is the cost of an error, A the cost of an abstention (a human review), c the cost of the calls (API equivalent). A total cost per question is `c + (wrong / 20) x E + (no answer / 20) x A`.

## 1. Tipping point

### 1.1 Chosen configuration against the 2-of-3 panel of TD 2

| Line of `configurations-td3.csv` | Right / no answer / wrong | Cost of the calls, 20 questions |
|---|---|---|
| Routing rule, customer use (first model + quorum) | 15 / 5 / 0 | N/A: 60/90 calls priced, known subtotal 0.032950 USD |
| 2-of-3 quorum (120B, Cohere, Qwen) | 15 / 4 / 1 (C09) | N/A: 40/60 calls priced, known subtotal 0.028903 USD |

The number that moves is E. Equal total costs:

```
c_rule + 0/20 x E + 5/20 x A  =  c_panel + 1/20 x E + 4/20 x A
E = A + 20 x (c_rule - c_panel)
```

Both configurations read the same 20 trace lines of gpt-oss-120b, Cohere and Qwen. The routing rule adds the 20 calls of gpt-oss-20b (0.004047 USD, line "Single model: gpt-oss-20b") and 10 calls of Dots, which has no billed route (N/A). So `20 x (c_rule - c_panel)` = 0.032950 - 0.028903 = 0.004047 USD, plus the unpriced Dots calls:

```
E* = A + 0.004047 USD + (10 Dots calls: N/A)
```

Below E*, the 2-of-3 panel is cheaper; above E*, the routing rule is cheaper. `decision.md` states that an error costs more than an abstention: a wrong figure reaches the customer, an abstention goes to a human review. The priced difference, 0.004047 USD for twenty questions, is small next to one human review. Our use case is above the tipping point as soon as one error costs more than one review plus this difference: the recommendation holds.

### 1.2 Chosen configuration against gpt-oss-120b alone

On this batch both have 0 wrong answers out of 20, so the cost of an error cannot change the decision. The number that moves is the true wrong-answer rate p of gpt-oss-120b alone, which has no check:

```
c_120 + p x E  =  c_rule + 0 x E + 5/20 x A
p* = (5/20 x A + c_rule - c_120) / E
```

c_120 = 0.007776 / 20 = 0.000389 USD. c_rule is N/A, at least 0.032950 / 20 = 0.001648 USD from the priced calls, so `c_rule - c_120` is at least 0.001259 USD. Next to A, this is small: p* is about `0.25 x A / E`. If an error costs 10 human reviews, p* is about 2.5 %; if it costs 100, about 0.25 %. Above p*, the routing rule with its check is cheaper than gpt-oss-120b alone.

## 2. Uncertainty

95 % Wilson interval, n = 20, z = 1.96: `centre = (p + z²/(2n)) / (1 + z²/n)`, `half-width = z x sqrt(p(1-p)/n + z²/(4n²)) / (1 + z²/n)`.

| Frequency used by the decision | Observed | 95 % interval |
|---|---|---|
| Wrong answers, routing rule customer use | 0 of 20 | 0 % to 16.1 % |
| Wrong answers, gpt-oss-120b alone | 0 of 20 | 0 % to 16.1 % |
| Wrong answers, 2-of-3 panel of TD 2 | 1 of 20 | 0.9 % to 23.6 % |
| No answer (human review), routing rule customer use | 5 of 20 | 11.2 % to 46.9 % |

For 5 of 20: p = 0.25, centre = 0.290, half-width = 0.178, interval 0.112 to 0.469.

**The decision read at the upper bound.**

- gpt-oss-120b alone at 16.1 % wrong answers: its errors cost 0.161 x E per question, against 0.25 x A plus at least 0.001259 USD for the routing rule. 0.161 x E exceeds 0.25 x A as soon as E > 1.55 x A. Unless an error costs less than about one and a half human reviews, the check pays off at the upper bound: the recommendation holds.
- The routing rule itself at its upper bound: up to 16.1 % wrong answers, so up to 0.161 x E per question. 0 of 20 is an observation of this batch, not a guarantee.
- No answer at 46.9 %: with the volume hypothesis of `decision.md` (48,000 requests a year), about 22,500 requests would go to human review instead of about 12,000. The cost of the reviews, not the cost of the calls, drives this configuration.
- 0 of 20 and 1 of 20 have overlapping intervals (0 % to 16.1 % and 0.9 % to 23.6 %): this batch does not show that the routing rule makes fewer errors than the 2-of-3 panel. The recommendation rests on the mechanism seen on C09 (a shared wrong value wins the 2-of-3 panel and not the 3-of-5 quorum) and on the rule that a figure shown to a customer needs a quorum or a deterministic check.

## 3. Limits

- Twenty questions, not independent (same database, same prompt, same date conventions) and not drawn from real traffic.
- The reference values exist only on this test bench.
- The lines of the model of the day are replayed pilot rows, not calls of the day.
- Twenty questions give no general error rate, no permanent ranking of the models and no error bound guaranteed by a quorum.
- The cost of the calls of every configuration that calls Cohere, Dots or the model of the day is N/A: no billed route of the exact same model. The tipping points use the known subtotals as lower bounds only, never as totals.
- E and A are not figures given by a business: `decision.md` states them as assumptions (A = 3.63 USD, E = 20 x A = 72.60 USD). The tipping points above keep A as a symbol, so they hold whatever the amounts; with these, E* is about 3.63 USD (section 1.1) and p* about 1.25 % (section 1.2).
- The routing rule was built and evaluated on the same twenty questions.
