# Checking two costs by hand

Jonas (Daiki4529), 11 December 2026.

I recomputed two figures of [configurations-td3.md](configurations-td3.md) by hand to check the script: gpt-oss-120b alone, and our routing rule (dashboard use). The Excel file with my calculations is [verification-couts.xlsx](verification-couts.xlsx).

## What I used

- The tokens of each call in [traces-td1.csv](../traces-td1.csv). I only counted `tokens_completion` as output, because Groq already includes the reasoning tokens in it.
- The prices of 2 December 2026 in [day-prices.csv](day-prices.csv), in USD per million tokens: gpt-oss-120b 0.33 in / 0.71 out, gpt-oss-20b 0.17 in / 0.36 out.
- The formula from [methode-cout-en.md](../methode-cout-en.md): (input tokens x input price + output tokens x output price) / 1,000,000.

## gpt-oss-120b alone

I added up the 20 calls: 12,814 input tokens and 4,997 output tokens.

(12,814 x 0.33 + 4,997 x 0.71) / 1,000,000 = **0.007776 USD**

## Routing rule

Our rule sends the 8 age questions (F2) to gpt-oss-120b and the 12 other questions to gpt-oss-20b, so I added up the tokens separately for each model:

- gpt-oss-20b, 12 calls: 7,663 in, 1,806 out → (7,663 x 0.17 + 1,806 x 0.36) / 1,000,000 = 0.001953 USD
- gpt-oss-120b, 8 calls: 5,151 in, 3,195 out → (5,151 x 0.33 + 3,195 x 0.71) / 1,000,000 = 0.003968 USD

Total: **0.005921 USD**

## Comparison

| | My calculation | Expected | configurations-td3.md |
|---|---:|---:|---:|
| gpt-oss-120b alone | 0.007776 | 0.007776 | 0.007776 |
| Routing rule | 0.005921 | 0.005921 | 0.005921 |

Both are the same as the table.

When I did my first check, the table still showed 0.004920 and 0.003806, because the script was still using the old kit prices of 5 October (0.15 / 0.60 for the 120B). The tokens were the same, only the prices differed. The table has been updated since then.

This is only the API-equivalent cost for these 20 questions, not what we actually paid (that is 0, we used the free plans).
