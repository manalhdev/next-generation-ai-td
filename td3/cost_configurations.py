"""TD 3 step 1: the configuration table, from the stored TD 1 traces.

Usage (from the repository root):  python3 td3/cost_configurations.py
Reads traces-td1.csv (100 real calls of 21 October 2026), reference-td1.csv and
questions-td1.json. No network, no key. Writes td3/configurations-td3.csv and
prints the same table in Markdown.

Two cost columns that never mix:
  - api_equivalent_usd: tokens x dated price of a billed route of the EXACT same model
    (methode-cout-en.md, Groq Developer prices checked on 2026-10-05);
  - real_spend: what the sub-group paid; 0 only with dated evidence of the free plan
    (screenshots of the plans), never derived from an empty cost_native field.
If one call of a configuration has no price, the total is N/A: the known subtotal and
the coverage (priced calls / all calls) are given, labelled as such.

Assumption: Groq counts reasoning tokens inside tokens_completion, so tokens_reasoning
is information only and is not added (methode-cout-en.md, step 1).
"""
import csv
import importlib.util
import json
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "td3" / "configurations-td3.csv"

# USD excl. tax per million tokens, Groq Developer route, checked 2026-10-05 (methode-cout-en.md, step 2).
PRICES = {
    "openai/gpt-oss-120b": (0.15, 0.60),
    "openai/gpt-oss-20b": (0.075, 0.30),
    "qwen/qwen3.8-27b": (0.80, 4.00),
    # cohere/north-mini-code:free and dots-studio/dots-3-note-preview:free: no billed route of the
    # exact same model documented -> N/A (methode-cout-en.md, step 2).
}
PRICE_SOURCE = "Groq Developer, console.groq.com/docs/models, checked 2026-10-05 (methode-cout-en.md)"

M120, M20, QWEN = "openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"
COHERE, DOTS = "cohere/north-mini-code:free", "dots-studio/dots-3-note-preview:free"
PROVIDER = {M120: "groq", M20: "groq", QWEN: "groq", COHERE: "openrouter", DOTS: "openrouter"}
PANEL_3 = [M120, COHERE, QWEN]          # fixed panel of atelier-vote.py
PANEL_5 = [M120, COHERE, QWEN, M20, DOTS]


def load_vote():
    """Our own Orchestrateur.vote_k_sur_n, as completed in TD 2."""
    spec = importlib.util.spec_from_file_location("student_skeleton", ROOT / "skeleton-multi-llm-en.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return lambda proposals, k: module.Orchestrateur.vote_k_sur_n(None, proposals, k)


def family(question_type: str) -> str:
    """Routing family of td2/C-routing/routing-rule.md: any age-on-a-date question is F2,
    age at the order is F2b, everything else (period, product list) is F1/F3."""
    if "age on a reference date" in question_type:
        return "F2"
    if "age at the time of the order" in question_type:
        return "F2b"
    return "F1/F3"


def main():
    rows = [r for r in csv.DictReader(open(ROOT / "traces-td1.csv", encoding="utf-8")) if r["nature"] == "real"]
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

    def last(model, case):
        return calls[(model, case)][-1]

    def value(model, case):
        r = last(model, case)
        return int(r["value"]) if r["verdict"] in {"correct", "incorrect"} and r["value"] != "" else None

    def proposals(models, case):
        out = []
        for m in models:
            v = value(m, case)
            out.append(SimpleNamespace(provider=PROVIDER[m], model_requested=m, value=v,
                                       verdict="executed" if v is not None else "error"))
        return out

    def outcome(delivered, case):
        """correct / incorrect / abstention / error, compared with the reference AFTER the decision."""
        if delivered == "abstain":
            return "abstention"
        if delivered is None:
            return "error"
        return "correct" if delivered == refs[case] else "incorrect"

    configs = []

    def add(name, plan):
        """plan: {case: (models called, delivered value or 'abstain')}."""
        n_calls = priced = tin = tout = 0
        usd = 0.0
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
                    if m in PRICES and r["tokens_prompt"] != "" and r["tokens_completion"] != "":
                        i, o_ = int(r["tokens_prompt"]), int(r["tokens_completion"])
                        priced += 1
                        tin += i
                        tout += o_
                        usd += (i * PRICES[m][0] + o_ * PRICES[m][1]) / 1e6
        complete = priced == n_calls
        configs.append({
            "configuration": name,
            "cases": len(plan),
            "correct": counts["correct"],
            "abstentions": counts["abstention"],
            "incorrect": counts["incorrect"],
            "errors": counts["error"],
            "wrong_cases": " ".join(wrong),
            "calls_incl_retries": n_calls,
            "priced_calls": f"{priced}/{n_calls}",
            "input_tokens_priced": tin,
            "output_tokens_priced": tout,
            "api_equivalent_usd": f"{usd:.6f}" if complete else "N/A",
            "known_subtotal_usd": "" if complete else f"{usd:.6f} (subtotal of {priced}/{n_calls} calls, not the total)",
            "api_usd_per_question": f"{usd / len(plan):.6f}" if complete else "N/A",
            "real_spend": "0 USD: Groq Free plan and OpenRouter :free routes (dated evidence to attach); cost_native left empty when absent",
            "price_source": PRICE_SOURCE,
        })

    # 1. Cheapest single model, and 2. best single model (TD 1 table: 20B 19/20, 120B 20/20).
    add("Single model: gpt-oss-20b (cheapest)", {c: ([M20], value(M20, c)) for c in cases})
    add("Single model: gpt-oss-120b (best)", {c: ([M120], value(M120, c)) for c in cases})

    # 3. and 4. Quorums with our vote_k_sur_n: every member queried counts as a call.
    def quorum(models, k):
        plan = {}
        for c in cases:
            d = vote(proposals(models, c), k)
            plan[c] = (models, d["value"] if d["consensus"] else "abstain")
        return plan
    add("2-of-3 quorum (120B, Cohere, Qwen)", quorum(PANEL_3, 2))
    add("3-of-5 quorum (five TD 1 models)", quorum(PANEL_5, 3))

    # 5. Routing rule, dashboard use: first model of the family only (td2/C-routing/routing-rule.md).
    first = {"F1/F3": M20, "F2": M120, "F2b": M20}
    add("Routing rule, dashboard use (first model only)", {c: ([first[fam[c]]], value(first[fam[c]], c)) for c in cases})

    # 6. Routing rule, customer use: first model + quorum check (2-of-3 on F1/F3, 3-of-5 on F2 and F2b).
    #    The delivered value is the quorum's; an abstention goes to human review. The first model is
    #    already a member of the quorum on F2 (120B) and on F2b (20B), so it is not called twice there.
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

    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(configs[0]))
        w.writeheader()
        w.writerows(configs)

    print("| Configuration | Correct / abstentions / wrong | Calls | Priced calls | API equivalent (20 q.) | Per question | Real spend |")
    print("|---|---|---|---|---|---|---|")
    for c in configs:
        api = c["api_equivalent_usd"] if c["api_equivalent_usd"] != "N/A" else f"N/A (subtotal {c['known_subtotal_usd'].split(' ')[0]})"
        print(f"| {c['configuration']} | {c['correct']} / {c['abstentions']} / {c['incorrect']} | {c['calls_incl_retries']} | "
              f"{c['priced_calls']} | {api} | {c['api_usd_per_question']} | 0 (free plans, evidence) |")
    print(f"\nWritten: {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
