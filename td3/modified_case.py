"""TD 3 step 5: the configuration table again, with the modified case of the day.

Usage (from the repository root):  python3 td3/modified_case.py
Fact of the day (td3/modified-case-en.md): the provider withdrew openai/gpt-oss-120b. Every call to
this model is refused before any answer: HTTP 404, no value, no token counter, cost 0. Nothing else
changes. Same traces, prices, vote and columns as td3/cost_configurations.py, plus access_failures.
Writes td3/modified-case-table.csv and prints it in Markdown.

Conventions (assignment, Step 1, and the modified case):
  - a refused call stays in calls_incl_retries and goes into access_failures; it has no tokens, it is
    not in known_usage_attempts, and it costs 0 (its HTTP 404 is the proof);
  - a quorum keeps its panel and its threshold; the withdrawn member stays in n and does not vote;
  - the routing rule keeps its text (td2/C-routing/routing-rule.md): on F2 the first model is
    gpt-oss-120b, and when it is unavailable the rule says "wait for the refill, else the paid route of
    the same model, else abstain"; no route serves this model any more, so the question has no answer
    today, and only the refused call is counted;
  - no answer = abstentions (the vote or the rule gives no value) + errors (a single model gives no value).
"""
import csv
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
TD3 = ROOT / "td3"
spec = importlib.util.spec_from_file_location("cost_configurations", TD3 / "cost_configurations.py")
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)

WITHDRAWN = cc.M120
OUT = TD3 / "modified-case-table.csv"


def main():
    prices, dates = cc.load_prices()
    rows = [r for r in csv.DictReader(open(ROOT / "traces-td1.csv", encoding="utf-8")) if r["nature"] == "real"]
    rows += list(csv.DictReader(open(TD3 / "traces-day-model.csv", encoding="utf-8")))
    refs = {r["case_id"]: int(r["revenue_cents"]) for r in csv.DictReader(open(ROOT / "reference-td1.csv", encoding="utf-8"))}
    import json
    questions = json.load(open(ROOT / "questions-td1.json", encoding="utf-8"))["questions"]
    fam = {q["id"]: cc.family(q["type"]) for q in questions}
    cases = [q["id"] for q in questions]
    vote = cc.load_vote()

    calls = {}
    for r in rows:
        calls.setdefault((r["model_requested"], r["case_id"]), []).append(r)
    for key in calls:
        calls[key].sort(key=lambda r: int(r["attempts"] or 1))

    def value(model, case):
        if model == WITHDRAWN:
            return None
        r = calls[(model, case)][-1]
        return int(r["value"]) if r["verdict"] in {"correct", "incorrect"} and r["value"] != "" else None

    def proposals(models, case):
        return [SimpleNamespace(provider=cc.PROVIDER[m], model_requested=m, value=value(m, case),
                                verdict="executed" if value(m, case) is not None else "error") for m in models]

    configs = []

    def add(name, plan):
        """plan: {case: (models called, delivered value, or 'abstain', or None for a single model with no value)}."""
        n_calls = refused = known = 0
        natures = set()
        cost = {"day": [0, 0.0], "kit": [0, 0.0]}
        tin = tout = 0
        counts = {"correct": 0, "incorrect": 0, "abstention": 0, "error": 0}
        wrong = []
        for case, (models, delivered) in plan.items():
            if delivered == "abstain":
                counts["abstention"] += 1
            elif delivered is None:
                counts["error"] += 1
            elif delivered == refs[case]:
                counts["correct"] += 1
            else:
                counts["incorrect"] += 1
                wrong.append(case)
            for m in models:
                for r in calls[(m, case)]:
                    n_calls += 1
                    natures.add(r["nature"])
                    if m == WITHDRAWN:
                        refused += 1
                        continue
                    if r["tokens_prompt"] == "" or r["tokens_completion"] == "":
                        continue
                    known += 1
                    i, o = int(r["tokens_prompt"]), int(r["tokens_completion"])
                    tin += i
                    tout += o
                    for which in ("day", "kit"):
                        p = prices.get(m, {}).get(which)
                        if p:
                            cost[which][0] += 1
                            cost[which][1] += (i * p[0] + o * p[1]) / 1e6

        def total(which):
            priced, usd = cost[which]
            if known == 0:
                return "0.000000", "0.000000", "every call refused (HTTP 404): cost 0"
            if priced == known:
                return f"{usd:.6f}", f"{usd / len(plan):.6f}", ""
            if priced == 0:
                return "N/A", "N/A", "no billed route of the exact same model"
            return "N/A", "N/A", f"{usd:.6f} ({priced}/{known} answered calls priced; subtotal, not the total)"

        day_total, day_per_q, day_sub = total("day")
        kit_total, kit_per_q, kit_sub = total("kit")
        if natures == {"replay"}:
            spend = "not consumption of the day (replayed pilot counters)"
        elif natures == {"real", "replay"}:
            spend = ("0 USD for the real calls (td3/preuves-prix-depense.md); "
                     "the replayed rows of the model of the day are not consumption of the day")
        else:
            spend = "0 USD (Groq Free plan, OpenRouter :free routes with cost_native 0; td3/preuves-prix-depense.md)"
        configs.append({
            "configuration": name, "nature": " + ".join(sorted(natures)), "cases": len(plan),
            "correct": counts["correct"], "abstentions": counts["abstention"], "incorrect": counts["incorrect"],
            "errors": counts["error"], "wrong_cases": " ".join(wrong),
            "calls_incl_retries": n_calls, "access_failures": refused, "known_usage_attempts": known,
            "costed_attempts_day": cost["day"][0],
            "coverage_day": f"{cost['day'][0]}/{known}" if known else "0/0 (no call answered)",
            "input_tokens": tin, "output_tokens": tout,
            "api_day_usd": day_total, "api_day_usd_per_question": day_per_q, "api_day_known_subtotal": day_sub,
            "api_kit_usd": kit_total, "api_kit_known_subtotal": kit_sub,
            "real_spend": spend,
            "price_source": f"Groq Developer {dates['day']} and kit {dates['kit']}, td3/day-prices.csv",
        })

    M120, M20, COHERE, QWEN, DOTS, DAY = cc.M120, cc.M20, cc.COHERE, cc.QWEN, cc.DOTS, cc.DAY

    def quorum(models, k):
        plan = {}
        for c in cases:
            d = vote(proposals(models, c), k)
            plan[c] = (models, d["value"] if d["consensus"] else "abstain")
        return plan

    add("Single model: gpt-oss-20b (cheapest)", {c: ([M20], value(M20, c)) for c in cases})
    add("Single model: gpt-oss-120b (best)", {c: ([M120], value(M120, c)) for c in cases})
    add("2-of-3 quorum (120B, Cohere, Qwen)", quorum(cc.PANEL_3, 2))
    add("2-of-3 quorum of the day (120B, 20B, model of the day)", quorum(cc.PANEL_DAY, 2))
    add("3-of-5 quorum (five TD 1 models)", quorum(cc.PANEL_5, 3))
    first = {"F1/F3": M20, "F2": M120, "F2b": M20}
    dash = {}
    for c in cases:
        m = first[fam[c]]
        dash[c] = ([m], "abstain") if m == WITHDRAWN else ([m], value(m, c))
    add("Routing rule, dashboard use (first model only)", dash)
    cust = {}
    for c in cases:
        if fam[c] == "F1/F3":
            d = vote(proposals(cc.PANEL_3, c), 2)
            cust[c] = ([M20] + cc.PANEL_3, d["value"] if d["consensus"] else "abstain")
        elif fam[c] == "F2":
            cust[c] = ([M120], "abstain")
        else:
            d = vote(proposals(cc.PANEL_5, c), 3)
            cust[c] = (cc.PANEL_5, d["value"] if d["consensus"] else "abstain")
    add("Routing rule, customer use (first model + quorum)", cust)
    add("Model of the day alone: ling-3.0-flash-sante (replay)", {c: ([DAY], value(DAY, c)) for c in cases})

    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(configs[0]))
        w.writeheader()
        w.writerows(configs)
    print("| Configuration | Correct / no answer / wrong | Calls | Refused (404) | Coverage | API equivalent | Per question |")
    print("|---|---|---|---|---|---|---|")
    for c in configs:
        api = c["api_day_usd"] if c["api_day_usd"] != "N/A" else f"N/A ({c['api_day_known_subtotal']})"
        print(f"| {c['configuration']} | {c['correct']} / {c['abstentions'] + c['errors']} / {c['incorrect']} | {c['calls_incl_retries']} | "
              f"{c['access_failures']} | {c['coverage_day']} | {api} | {c['api_day_usd_per_question']} |")
    print(f"\nWritten: {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
