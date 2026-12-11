# TD 3 — Evidence for prices, real spend and token counting

Session of 11 December 2026, sub-group 1. Used by `td3/cost_configurations.py` and `td3/configurations-td3.md`.

## 1. Prices of the billed routes

Source: [day-prices.csv](day-prices.csv) (Manal Hassan, 11 December 2026). Prices in USD excl. tax per million tokens.

| Model | Billed route | Input / output, 2026-12-02 | Input / output, kit 2026-10-05 | Source |
|---|---|---|---|---|
| openai/gpt-oss-120b | Groq Developer | 0.33 / 0.71 | 0.15 / 0.60 | [Groq models](https://console.groq.com/docs/models), `methode-cout-en.md` |
| openai/gpt-oss-20b | Groq Developer | 0.17 / 0.36 | 0.075 / 0.30 | same |
| qwen/qwen3.8-27b | Groq Developer | 0.80 / 4.00 | 0.80 / 4.00 | same |
| cohere/north-mini-code:free | none documented for the exact same model | N/A | N/A | `methode-cout-en.md`, step 2 (2026-10-14) |
| dots-studio/dots-3-note-preview:free | none documented for the exact same model | N/A | N/A | same |
| inclusionai/ling-3.0-flash-sante:free | none: no endpoint serves this model | N/A | N/A | [OpenRouter endpoints](https://openrouter.ai/api/v1/models/inclusionai/ling-3.0-flash-sante/endpoints), 2026-12-02 |

The table of the day uses the 2026-12-02 prices; the kit prices are kept beside them, so that a figure from TD 2 (kit prices) can still be traced.

## 2. Real spend

| Route | Rows in `traces-td1.csv` | `cost_native` in the trace | Real spend | Evidence |
|---|---|---|---|---|
| OpenRouter `:free` (Cohere, Dots) | 40 | 0 on all 40 rows | 0 USD | Native cost reported by OpenRouter for each call (`cost_native` = 0); route `:free` with `provider.max_price 0` in `modeles-autorises.json` |
| Groq (120B, 20B, Qwen) | 60 | empty on all 60 rows | 0 USD, from the plan, not from the trace | Groq Free plan on the keys of members A, B and D: screenshots of each account's plan page, dated 11 December 2026, to add in `td3/evidence/` |
| Model of the day (replay) | 20 in `td3/traces-day-model.csv` | 0 | N/A for the day | Replayed pilot rows of 2026-09-25: not consumption of the day |

The Groq `cost_native` fields stay empty in the traces: an empty field is a missing measurement, not 0. The 0 of the real-spend column comes from the plan.

[Groq billing FAQ](https://console.groq.com/docs/billing-faqs), read 11 December 2026: the Developer tier is pay-as-you-go, and moving from Free to Developer requires a valid payment method. The page does not state in words that Free usage is never billed; the account screenshots are the direct evidence.

## 3. Reasoning tokens: counted inside the output tokens

The Groq documentation read on 11 December 2026 ([reasoning](https://console.groq.com/docs/reasoning), [billing FAQ](https://console.groq.com/docs/billing-faqs)) does not say whether `completion_tokens` includes the reasoning tokens. Our traces answer it:

- On the 40 Groq rows that report reasoning (gpt-oss-120b and gpt-oss-20b), `tokens_reasoning` is never larger than `tokens_completion` (40/40).
- `groq:openai/gpt-oss-20b:C17` (2026-10-21 13:42:43 UTC): `tokens_completion` 617, `tokens_reasoning` 476, with `max_completion_tokens` 1024 (`modeles-autorises.json`). Counted separately, the call would have produced 1,093 tokens, over its cap; the answer was complete and correct. So the 476 reasoning tokens are part of the 617.

Consequence for the cost: output tokens = `tokens_completion`, and `tokens_reasoning` is not added (`methode-cout-en.md`, step 1). Adding it would count 2,895 tokens twice for gpt-oss-120b and 3,064 for gpt-oss-20b.

Qwen (`reasoning_effort` none) and the OpenRouter routes (reasoning disabled) report no reasoning tokens.

## Groq plan screenshots (11 December 2026)

| Member | Model of TD 1 | Screenshot | What it shows |
|---|---|---|---|
| A, Axel | gpt-oss-120b | [groq-plan-A-axel-2026-12-11.png](evidence/groq-plan-A-axel-2026-12-11.png) | Billing > Plans: Free, $0, "Current Plan"; no date on the screen, taken on 11 December 2026 |
| B, Ines | gpt-oss-20b | [groq-plan-B-ines-2026-12-11.jpg](evidence/groq-plan-B-ines-2026-12-11.jpg) | Billing > Plans: Free, $0, "Current Plan"; clock 15:27, 11/12/2026 |
| D, Marie | qwen3.8-27b | [groq-plan-D-marie-2026-12-11.jpg](evidence/groq-plan-D-marie-2026-12-11.jpg) | Billing > Plans: Free, $0, "Current Plan"; clock 15:26, 11/12/2026 |

- [x] Screenshots of the Groq plan of the accounts of members A, B and D, dated 11 December 2026, in `td3/evidence/`.

Each screenshot shows the plan on 11 December, not on 21 October, the day of the calls. No upgrade to Developer was possible in between without a payment method, and on two of the accounts Groq shows that Developer upgrades are temporarily unavailable.
