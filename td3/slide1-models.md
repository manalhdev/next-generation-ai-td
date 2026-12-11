# Slide 1 - The five models we compared

Owner: Axel (axel12334556). Data: TD 1 batch of 21 October 2026 (100 real calls), plus the model of the day (20 replayed rows of the pilot of 25 September 2026, shown apart and never counted with the real ones).

## Title on the slide

**Same prompt, same 20 questions: only gpt-oss-120b got all of them right**

## Left half: the map of the 100 answers

Image: `slide1-map-100-answers.png` (built from `model-question-comparison-en.csv` and `td3/traces-day-model.csv`).

What it shows in one look:
- Period and product questions: green for everyone except one typo (Qwen, C06).
- Age questions: that is where the red is. 21 of the 22 failures are on age.
- Every call came back with HTTP 200. No refused access, no timeout, no truncated output. When a model failed, it was the SQL it wrote.
- Model of the day (replay): 18/20, and its two misses are age questions too. C18 only keeps orders placed exactly on the 25th birthday (25290 instead of 62480). C19 only keeps a customer born on 2001-09-25 exactly (0 instead of 1990).

## Right half: why the models failed (22 cells)

| What went wrong in the SQL | Cells | Example |
|---|---|---|
| Birthday boundary: forgets the people born in 2000 who have not had their birthday yet, or gets the exact birthday day wrong | 6 | north-mini-code on C02: 321340 instead of 590320, only the people born in 2001 are counted |
| Age filter missing or wrong bound ("at least 25", "born in the last 26 years", age not filtered at all) | 5 | dots on C16: 1367540 instead of 376740, everyone older than 25 is kept |
| Condition that can never be true, so the sum is empty and comes back as 0 | 4 | qwen on C09: `md(order) >= md(birth) AND md(order) < md(birth)` |
| Question misread (adds an order period nobody asked for, age at the order instead of on the date, month and year swapped) | 4 | north-mini-code on C09: adds orders from 2026-09-26 to 2027-09-26, base ends on 2026-09-20 |
| Invalid SQL, nothing ran | 3 | qwen on C06: `COALESE` instead of `COALESCE` |

Every cause was checked by re-running the model's SQL (or a corrected version) on `data/boutique.sqlite` and finding its exact value. Details per cell: `explanation` column of `model-question-comparison-en.csv`.

## Bottom band: model sheet

| Model | Access used | Result on the 20 questions | Age questions | Public index (28 Sep 2026) | Paid route, USD per M tokens in / out, 2 Dec 2026 |
|---|---|---|---|---|---|
| gpt-oss-120b | Groq, Free plan | 20/20 | 10/10 | 11.6 | 0.33 / 0.71 (was 0.15 / 0.60) |
| gpt-oss-20b | Groq, Free plan | 19/20 | 9/10 | 9 | 0.17 / 0.36 (was 0.075 / 0.30) |
| qwen3.8-27b | Groq, Free plan | 14/20 | 5/10 | 33.7 | 0.80 / 4.00 (unchanged) |
| dots-3-note-preview | OpenRouter `:free` | 13/20 | 3/10 | N/A | N/A (no paid route of the same model) |
| north-mini-code | OpenRouter `:free` | 12/20 | 2/10 | N/A | N/A (no paid route of the same model) |
| ling-3.0-flash-sante (model of the day) | replay of the 25 Sep pilot, no call today | 18/20 (replay) | 8/10 | N/A | N/A (no endpoint serves this model) |

Sources: results from `results/families-td1.md` (the age column counts every question with an age condition, combined ones included, so it overlaps the others). Index from `portefeuille-modeles-en.md`. Prices: Groq Developer route, Groq model catalogue, prices of 2 December 2026 from `td3/day-prices.csv`; the kit prices of 5 October 2026 are in brackets. Same values as `td3/preuves-prix-depense.md` and `td3/configurations-td3.md`. Real spend was 0 for the five TD 1 models (Groq Free plan, OpenRouter `:free` route with `cost_native` 0); for the model of the day it is N/A, since replayed rows are not consumption of the day.

## One sentence to keep in mind

The public index did not predict our result: qwen has the highest index (33.7) and came fourth, gpt-oss-120b has a modest one (11.6) and made no mistake. You measure a model on your own questions.

## Speaker notes (about 1 minute, in English)

"We sent the same prompt to five free models, on the same twenty revenue questions, and we checked each answer against a reference we computed ourselves on the database. Green is right, red is a wrong amount, yellow is a query that did not even run.

The first thing you see is that period and product questions are easy: everybody gets them, except one typo from Qwen. All the red is on age questions. Being exactly 25 on a date means you check the month and day of the birthday, and most models only looked at the year, or wrote a condition that can never be true.

Second, every call returned HTTP 200. So no failure comes from access or quotas, it comes from the SQL the model wrote.

Third, gpt-oss-120b was right twenty times out of twenty, the 20B version nineteen. The public index would have told us to pick Qwen, which came fourth. That is why the routing rule and the costs in the next slides start from our own table, not from a ranking.

The last line is the model of the day. These are replayed rows from a pilot run, not calls we made, so we keep them apart. It gets 18 out of 20, and again both misses are age questions."

## Questions I should be ready for

- *Where is the trace line for one of these cells?* Open `traces-td1.csv`, filter on `cell_id`, for example `groq:qwen/qwen3.8-27b:C06`: SQL with `COALESE`, verdict `sql_invalid`, HTTP 200.
- *Why is the model of the day on a separate line?* Its rows are `nature = replay`: SQL from the 25 September pilot re-run on our base. They keep the pilot's tokens and latency, they are not today's consumption, and the course says a replayed row never enters a real count.
- *Why did the prices change the cost?* gpt-oss-120b went from 0.15 / 0.60 to 0.33 / 0.71 and gpt-oss-20b from 0.075 / 0.30 to 0.17 / 0.36 on 2 December. Same tokens, higher price: the API-equivalent cost goes up, the real spend stays 0.
- *Is 20/20 a guarantee?* No. Twenty questions, one run each. With 0 errors out of 20, the 95 % interval on the error rate still goes up to about 16 %.
- *Why do the zeros matter?* Several wrong answers are 0 because an empty filter plus `COALESCE` gives 0, and 0 is also a real answer (C06, C14). That is why a 0 gets an extra check in our routing rule.
