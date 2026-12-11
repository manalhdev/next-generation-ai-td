"""TD 3 step 1: the configuration table, from the stored traces.

Usage (from the repository root):  python3 td3/cost_configurations.py
Reads traces-td1.csv (100 real calls of 21 October 2026), td3/traces-day-model.csv
(model of the day, replayed rows), reference-td1.csv, questions-td1.json and
td3/day-prices.csv. No network, no key. Writes td3/configurations-td3.csv and
td3/configurations-td3.md.

Cost columns that never mix:
  - api_day_usd: tokens x Groq Developer price of the day (2026-12-02, td3/day-prices.csv);
  - api_kit_usd: the same tokens x kit price (2026-10-05, methode-cout-en.md), for comparison;
  - real_spend: what the sub-group paid, from the trace evidence and the plans used
    (td3/preuves-prix-depense.md), never derived from an empty cost_native field.
If one call of a configuration has no price for the exact same model, its total is N/A:
the known subtotal and the coverage (priced calls / all calls) are given, labelled as such.

Reasoning tokens are counted inside tokens_completion by Groq (td3/preuves-prix-depense.md,
section 3), so tokens_reasoning is information only and is not added.
A replayed row keeps the counters of its pilot run: it is not consumption of the day.
"""
import csv
import importlib.util
import json
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
TD3 = ROOT / "td3"

M120, M20, QWEN = "openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"
COHERE, DOTS = "cohere/north-mini-code:free", "dots-studio/dots-3-note-preview:free"
DAY = "inclusionai/ling-3.0-flash-sante:free"
PROVIDER = {M120: "groq", M20: "groq", QWEN: "groq", COHERE: "openrouter", DOTS: "openrouter", DAY: "openrouter"}
PANEL_3 = [M120, COHERE, QWEN]          # fixed panel of atelier-vote.py
PANEL_5 = [M120, COHERE, QWEN, M20, DOTS]
PANEL_DAY = [M120, M20, DAY]            # 2-of-3 quorum of the day (statement, line 5)


def number(text):
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def load_prices():
    """{model: {"day": (in, out) or None, "kit": (in, out) or None}} from td3/day-prices.csv."""
    prices, dates = {}, {}
    for r in csv.DictReader(open(TD3 / "day-prices.csv", encoding="utf-8")):
        day = (number(r["input_usd_per_million"]), number(r["output_usd_per_million"]))
        kit = (number(r["kit_input_usd_per_million"]), number(r["kit_output_usd_per_million"]))
        prices[r["model_id"]] = {"day": day if None not in day else None,
                                 "kit": kit if None not in kit else None}
        if None not in day:
            dates["day"] = r["price_date"]
        if None not in kit:
            dates["kit"] = r["kit_price_date"]
    return prices, dates


def load_vote():
    """Our own Orchestrateur.vote_k_sur_n, as completed in TD 2."""
    spec = importlib.util.spec_from_file_location("student_skeleton", ROOT / "skeleton-multi-llm-en.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return lambda proposals, k: module.Orchestrateur.vote_k_sur_n(None, proposals, k)


def family(question_type):
    """Routing family of td2/C-routing/routing-rule.md."""
    if "age on a reference date" in question_type:
        return "F2"
    if "age at the time of the order" in question_type:
        return "F2b"
    return "F1/F3"


def main():
    prices, dates = load_prices()
    rows = [r for r in csv.DictReader(open(ROOT / "traces-td1.csv", encoding="utf-8")) if r["nature"] == "real"]
    rows += list(csv.DictReader(open(TD3 / "traces-day-model.csv", encoding="utf-8")))
    refs = {r["case_id"]: int(r["revenue_cents"]) for r in csv.DictReader(open(ROOT / "reference-td1.csv", encoding="utf-8"))}
    questions = json.load(open(ROOT / "questions-td1.json", encoding="utf-8"))["questions"]
    fam = {q["id"]: family(q["type"]) for q in questions}
    cases = [q["id"] for q in questions]
    vote = load_vote()

    # Every attempt is a call; the last attempt settles the verdict.
    calls = {}
    for r in rows:
        calls.setdefault((r["model_requested"], r["case_id"]), []).append(r)
    for key in calls:
        calls[key].sort(key=lambda r: int(r["attempts"] or 1))

    def value(model, case):
        r = calls[(model, case)][-1]
        return int(r["value"]) if r["verdict"] in {"correct", "incorrect"} and r["value"] != "" else None

    def proposals(models, case):
        out = []
        for m in models:
            v = value(m, case)
            out.append(SimpleNamespace(provider=PROVIDER[m], model_requested=m, value=v,
                                       verdict="executed" if v is not None else "error"))
        return out

    def outcome(delivered, case):
        """Compared with the reference AFTER the decision."""
        if delivered == "abstain":
            return "abstention"
        if delivered is None:
            return "error"
        return "correct" if delivered == refs[case] else "incorrect"

    configs = []

    def add(name, plan):
        """plan: {case: (models called, delivered value or 'abstain')}."""
        n_calls = 0
        known = 0                    # calls that returned token counters
        natures = set()
        cost = {"day": [0, 0.0, 0, 0], "kit": [0, 0.0, 0, 0]}   # priced calls, usd, input, output
        counts = {"correct": 0, "incorrect": 0, "abstention": 0, "error": 0}
        wrong = []
        for case, (models, delivered) in plan.items():
            o = outcome(delivered, case)
            counts[o] += 1
            if o == "incorrect":
                wrong.append(case)
            for m in models:
                for r in calls[(m, case)]:
                    n_calls += 1
                    natures.add(r["nature"])
                    if r["tokens_prompt"] == "" or r["tokens_completion"] == "":
                        continue
                    known += 1
                    i, o_ = int(r["tokens_prompt"]), int(r["tokens_completion"])
                    for which in ("day", "kit"):
                        p = prices.get(m, {}).get(which)
                        if p:
                            c = cost[which]
                            c[0] += 1
                            c[1] += (i * p[0] + o_ * p[1]) / 1e6
                            c[2] += i
                            c[3] += o_

        def total(which):
            priced, usd = cost[which][0], cost[which][1]
            if priced == 0:
                return "N/A", "N/A", "no billed route of the exact same model"
            if priced == n_calls:
                return f"{usd:.6f}", f"{usd / len(plan):.6f}", ""
            return "N/A", "N/A", f"{usd:.6f} ({priced}/{n_calls} calls priced; subtotal, not the total)"

        day_total, day_per_q, day_sub = total("day")
        kit_total, kit_per_q, kit_sub = total("kit")
        replay = natures == {"replay"}
        mixed = natures == {"real", "replay"}
        if replay:
            spend = "not consumption of the day (replayed pilot counters)"
        elif mixed:
            spend = ("0 USD for the real calls (td3/preuves-prix-depense.md); "
                     "the replayed rows of the model of the day are not consumption of the day")
        else:
            spend = "0 USD (Groq Free plan, OpenRouter :free routes with cost_native 0; td3/preuves-prix-depense.md)"
        configs.append({
            "configuration": name,
            "nature": " + ".join(sorted(natures)),
            "cases": len(plan),
            "correct": counts["correct"],
            "abstentions": counts["abstention"],
            "incorrect": counts["incorrect"],
            "errors": counts["error"],
            "wrong_cases": " ".join(wrong),
            "calls_incl_retries": n_calls,
            "known_usage_attempts": known,
            "costed_attempts_day": cost["day"][0],
            "coverage_day": f"{cost['day'][0]}/{known}" if known else "N/A",
            "input_tokens": sum(int(r["tokens_prompt"] or 0) for (m, c), rs in calls.items()
                                for r in rs if c in plan and m in plan[c][0]),
            "output_tokens": sum(int(r["tokens_completion"] or 0) for (m, c), rs in calls.items()
                                 for r in rs if c in plan and m in plan[c][0]),
            "api_day_usd": day_total,
            "api_day_usd_per_question": day_per_q,
            "api_day_known_subtotal": day_sub,
            "api_kit_usd": kit_total,
            "api_kit_known_subtotal": kit_sub,
            "real_spend": spend,
            "price_source": f"Groq Developer {dates['day']} and kit {dates['kit']}, td3/day-prices.csv",
        })

    add("Single model: gpt-oss-20b (cheapest)", {c: ([M20], value(M20, c)) for c in cases})
    add("Single model: gpt-oss-120b (best)", {c: ([M120], value(M120, c)) for c in cases})

    def quorum(models, k):
        plan = {}
        for c in cases:
            d = vote(proposals(models, c), k)
            plan[c] = (models, d["value"] if d["consensus"] else "abstain")
        return plan
    add("2-of-3 quorum (120B, Cohere, Qwen)", quorum(PANEL_3, 2))
    # Line 5 of the statement: the 2-of-3 quorum of the day (120B, 20B, model of the day).
    add("2-of-3 quorum of the day (120B, 20B, model of the day)", quorum(PANEL_DAY, 2))
    add("3-of-5 quorum (five TD 1 models)", quorum(PANEL_5, 3))

    # Routing rule (td2/C-routing/routing-rule.md), dashboard use: first model of the family only.
    first = {"F1/F3": M20, "F2": M120, "F2b": M20}
    add("Routing rule, dashboard use (first model only)", {c: ([first[fam[c]]], value(first[fam[c]], c)) for c in cases})

    # Routing rule, customer use: first model + quorum (2-of-3 on F1/F3, 3-of-5 on F2 and F2b);
    # the quorum's value is delivered, an abstention goes to human review. On F2 and F2b the
    # first model is a member of the quorum, so it is not called twice.
    plan = {}
    for c in cases:
        if fam[c] == "F1/F3":
            d = vote(proposals(PANEL_3, c), 2)
            models = [M20] + PANEL_3
        else:
            d = vote(proposals(PANEL_5, c), 3)
            models = PANEL_5
        plan[c] = (models, d["value"] if d["consensus"] else "abstain")
    add("Routing rule, customer use (first model + quorum)", plan)

    # Model of the day, replayed rows (pilot run): no billed route is served for it.
    add("Model of the day alone: ling-3.0-flash-sante (replay)", {c: ([DAY], value(DAY, c)) for c in cases})

    with open(TD3 / "configurations-td3.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(configs[0]))
        w.writeheader()
        w.writerows(configs)

    def show(total, sub):
        if total != "N/A":
            return total
        return f"N/A (subtotal {sub.split(' ')[0]})" if sub[:1].isdigit() else "N/A (no billed route)"

    lines = [
        "# TD 3 — Configuration table",
        "",
        f"Source: `python3 td3/cost_configurations.py`, run on `traces-td1.csv` (100 real calls of 21 October 2026, "
        f"no retry) and `td3/traces-day-model.csv` (model of the day, replayed pilot rows). API equivalent in USD "
        f"excl. tax: tokens x Groq Developer prices of {dates['day']} (`td3/day-prices.csv`); the kit prices of "
        f"{dates['kit']} are given for comparison. Real spend is a separate column (`td3/preuves-prix-depense.md`). "
        "N/A = at least one call has no billed price of the exact same model (Cohere, Dots, model of the day); the known "
        "subtotal and its coverage are in `configurations-td3.csv`, and are not the total. Reasoning tokens are inside "
        "`tokens_completion` (Groq) and are not added.",
        "",
        f"| Configuration | Correct / abstentions / wrong | Calls | Coverage | API equivalent, prices {dates['day']} | Per question | "
        f"API equivalent, kit prices {dates['kit']} | Real spend |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for c in configs:
        spend = {"replay": "N/A, replay", "real + replay": "0 (real calls); replay not counted"}.get(c["nature"], "0")
        lines.append(f"| {c['configuration']} | {c['correct']} / {c['abstentions']} / {c['incorrect']} | "
                     f"{c['calls_incl_retries']} | {c['coverage_day']} | {show(c['api_day_usd'], c['api_day_known_subtotal'])} | "
                     f"{c['api_day_usd_per_question']} | {show(c['api_kit_usd'], c['api_kit_known_subtotal'])} | {spend} |")
    (TD3 / "configurations-td3.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
