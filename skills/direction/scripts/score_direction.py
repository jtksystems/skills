#!/usr/bin/env python3
"""
Deterministic Core Seven rubric scorer for /direction.

Supports:
  - Single business evaluation (Mode A)
  - Multi-business comparative exploration & ranking (Mode B: {"candidates": [...]})

Computes all Course 1 slide-verified rubrics:
  1. Industry (/30) + Non-Industry & 4-criterion hard veto check
  2. Offer Part A — Customer View (/40) + sub-4-star iteration list
  3. Offer Part B — Business View (/20) + standardization & 5-yr durability check
  4. Unit Economics — Day-1 Cash Collection Multiple (___X) + Tier 1/2/3 + supplemental checks
  5. Big Idea (/50) + 4-criterion fatal-flaw veto check
  6. Messaging Angles (/25 each) + ICP Match <=2 rejection
  7. Proof Architecture (/20) across 4 tiers

Exit codes:
  0 = scored successfully
  1 = invalid input schema or out-of-range scores
"""
import argparse
import json
import sys

NON_INDUSTRY_KEYWORDS = {
    "ecommerce", "e-commerce", "saas", "agencies", "agency",
    "coaches", "consultants", "local businesses", "small businesses",
}

INDUSTRY_KEYS = ["ltv", "reach", "market_size", "pain", "spending_power", "growth"]
INDUSTRY_VETO_KEYS = ["ltv", "reach", "pain", "spending_power"]

OFFER_A_KEYS = [
    "cold_traffic", "must_buy", "obvious_value", "perceived_likelihood",
    "clear_deliverable", "time_to_first_value", "customer_effort", "risk_reversal",
]
OFFER_B_KEYS = ["cost_coverage", "standardized", "relevant_5yr", "leads_to_main"]

BIG_IDEA_KEYS = [
    "simple_repeatable", "icp_relevant", "unexpected_distinct", "concrete",
    "credible", "emotional", "stories", "offer_logical", "business_wide", "durable_ownable",
]
BIG_IDEA_FATAL_KEYS = ["simple_repeatable", "icp_relevant", "credible", "offer_logical"]

ANGLE_KEYS = ["icp_match", "problem_strength", "customer_language", "big_idea_connection", "offer_relevance"]
PROOF_KEYS = ["language", "content", "evidence", "time_in_business"]


def check_stars(scores: dict, keys: list, label: str) -> int:
    total = 0
    for k in keys:
        if k not in scores:
            raise ValueError(f"Missing {label} score key: '{k}'")
        v = scores[k]
        if not isinstance(v, int) or isinstance(v, bool) or not (1 <= v <= 5):
            raise ValueError(f"{label}.{k} must be an integer 1..5, got {v!r}")
        total += v
    return total


def band(score: int, thresholds: list) -> str:
    for lo, name in thresholds:
        if score >= lo:
            return name
    return thresholds[-1][1]


def score_candidate(data: dict) -> dict:
    name = data.get("business_name") or data.get("name") or "Unnamed Business"
    constraints = data.get("founder_constraints", {})
    proof_state = constraints.get("proof_state", "zero_proof")
    c7 = data.get("core_seven", data)

    # 1. Industry (/30)
    ind = c7["industry"]
    ind_total = check_stars(ind["scores"], INDUSTRY_KEYS, "industry.scores")
    ind_band = band(ind_total, [(27, "Excellent"), (24, "Good"), (20, "Neutral"), (15, "Poor"), (6, "Bad")])
    ind_vetoes = [k for k in INDUSTRY_VETO_KEYS if ind["scores"][k] <= 2]
    is_real = bool(ind.get("is_real_industry", True))
    ind_name_norm = str(ind.get("name", "")).strip().lower()
    if ind_name_norm in NON_INDUSTRY_KEYWORDS:
        is_real = False
    copy_paste = bool(ind.get("copy_paste_verified", is_real))
    ind_pass = (ind_total >= 20) and is_real and copy_paste and (len(ind_vetoes) == 0)

    # 2. Offer Part A (/40) & Part B (/20)
    offer = c7.get("offer")
    offer_res = None
    if offer:
        oa_total = check_stars(offer["part_a_scores"], OFFER_A_KEYS, "offer.part_a_scores")
        oa_band = band(oa_total, [(36, "Exceptional"), (32, "Strong"), (24, "Acceptable"), (16, "Weak"), (8, "Terrible")])
        sub_4 = [k for k in OFFER_A_KEYS if offer["part_a_scores"][k] < 4]
        ob_total = check_stars(offer["part_b_scores"], OFFER_B_KEYS, "offer.part_b_scores")
        ob_std_ok = offer["part_b_scores"]["standardized"] >= 4
        ob_5yr_ok = offer["part_b_scores"]["relevant_5yr"] >= 4
        guar_policy = str(offer.get("guarantee_policy", "")).lower()
        guar_violations = []
        if "work for free until" in guar_policy:
            guar_violations.append("Banned guarantee pattern: 'work for free until we do'.")
        if offer.get("guarantees_range", False):
            guar_violations.append("Banned guarantee pattern: wide numeric range.")
        if offer.get("guarantees_uncontrolled_outcome", False):
            guar_violations.append("Banned guarantee pattern: outcome not fully controlled by provider.")

        # Zero-proof tolerance: allow >=28 if perceived_likelihood (and optional risk_reversal skip) are the only sub-4 items
        non_exempt_sub4 = [k for k in sub_4 if k != "risk_reversal"]
        zp_only_pl = (proof_state == "zero_proof" and non_exempt_sub4 == ["perceived_likelihood"])
        oa_min = 28 if zp_only_pl else 32
        offer_pass = (oa_total >= oa_min) and (ob_total >= 14) and ob_std_ok and ob_5yr_ok and (len(guar_violations) == 0)
        offer_res = {
            "part_a_total": oa_total,
            "part_a_max": 40,
            "part_a_band": oa_band,
            "part_a_below_4": sub_4,
            "part_a_threshold_used": oa_min,
            "part_b_total": ob_total,
            "part_b_max": 20,
            "standardized_ok": ob_std_ok,
            "relevant_5yr_ok": ob_5yr_ok,
            "guarantee_violations": guar_violations,
            "passed": offer_pass,
        }

    # 3. Unit Economics (Cash Collection Multiple)
    ue = c7.get("unit_economics")
    ue_res = None
    if ue:
        cash = float(ue["day1_cash_collected"])
        cac = float(ue["estimated_cac"])
        fulfill = float(ue["full_fulfillment_cost"])
        total_cost = cac + fulfill
        mult = round(cash / total_cost, 2) if total_cost > 0 else (99.0 if cash > 0 else 0.0)
        if mult < 1.0:
            tier = "Tier 1: Losing Money (<1x)"
        elif mult < 2.0:
            tier = "Tier 2: Breaking Even & Working Toward 2X (1x to <2x)"
        else:
            tier = "Tier 3: Collecting 2X Or More (2x+)"
        upfront_cap_needed = float(ue.get("required_upfront_working_capital", total_cost))
        budget_upfront = float(constraints.get("cash_budget_upfront", 0))
        budget_ok = upfront_cap_needed <= budget_upfront if "cash_budget_upfront" in constraints else True
        gross_margin = round(((cash - fulfill) / cash) * 100, 1) if cash > 0 else 0.0
        ue_res = {
            "day1_cash_collected": cash,
            "estimated_cac": cac,
            "full_fulfillment_cost": fulfill,
            "total_direct_cost": total_cost,
            "cash_multiple_x": mult,
            "tier": tier,
            "gross_margin_pct": gross_margin,
            "required_upfront_working_capital": upfront_cap_needed,
            "within_upfront_budget": budget_ok,
            "passed": (mult >= 1.0) and budget_ok,
        }

    # 4. Big Idea (/50)
    bi = c7.get("big_idea")
    bi_res = None
    if bi:
        bi_total = check_stars(bi["scores"], BIG_IDEA_KEYS, "big_idea.scores")
        bi_band = band(bi_total, [(45, "Excellent"), (40, "Good"), (34, "Neutral"), (25, "Poor"), (10, "Bad")])
        bi_fatals = [k for k in BIG_IDEA_FATAL_KEYS if bi["scores"][k] <= 2]
        bi_min = 38 if proof_state == "zero_proof" else 40
        bi_pass = (bi_total >= bi_min) and (len(bi_fatals) == 0)
        bi_res = {
            "total": bi_total,
            "max": 50,
            "band": bi_band,
            "threshold_used": bi_min,
            "fatal_flaws": bi_fatals,
            "passed": bi_pass,
        }

    # 5. Messaging Angles (/25 each)
    msg = c7.get("messaging")
    msg_res = None
    if msg and msg.get("angles"):
        scored_angles = []
        for idx, ang in enumerate(msg["angles"], 1):
            atotal = check_stars(ang["scores"], ANGLE_KEYS, f"messaging.angles[{idx}].scores")
            icp_reject = ang["scores"]["icp_match"] <= 2
            status = "REJECT_ICP_MISMATCH" if icp_reject else ("WORKHORSE_CANDIDATE" if atotal >= 20 else ("NICHE_OR_IMPROVE" if atotal >= 15 else "REWRITE"))
            scored_angles.append({
                "angle": ang.get("label", f"Angle {idx}"),
                "type": ang.get("type", "problem"),
                "total": atotal,
                "max": 25,
                "status": status,
            })
        scored_angles.sort(key=lambda x: x["total"], reverse=True)
        msg_res = {
            "angles_scored": len(scored_angles),
            "workhorse_ready": sum(1 for a in scored_angles if a["status"] == "WORKHORSE_CANDIDATE"),
            "rejected_icp_mismatch": sum(1 for a in scored_angles if a["status"] == "REJECT_ICP_MISMATCH"),
            "angles": scored_angles,
        }

    # 6. Proof (/20)
    proof = c7.get("proof")
    proof_res = None
    if proof:
        p_total = check_stars(proof["scores"], PROOF_KEYS, "proof.scores")
        proof_res = {
            "total": p_total,
            "max": 20,
            "scores": proof["scores"],
            "proof_state": proof_state,
        }

    # Compute overall verdict
    if not ind_pass:
        verdict = "KILL" if (ind_total < 15 or not is_real) else "PIVOT"
    elif offer_res and ue_res and bi_res:
        if offer_res["passed"] and ue_res["passed"] and bi_res["passed"]:
            verdict = "GO"
        else:
            verdict = "IMPROVE"
    else:
        # Industry-only exploratory screen
        verdict = "SHORTLIST" if ind_total >= 24 else "CANDIDATE_NEEDS_HIGH_ICP"

    # Composite percentage for comparative ranking across Mode B candidates
    num = ind_total
    den = 30
    if offer_res:
        num += offer_res["part_a_total"] + offer_res["part_b_total"]
        den += 60
    if bi_res:
        num += bi_res["total"]
        den += 50
    if proof_res:
        num += proof_res["total"]
        den += 20
    composite_pct = round((num / den) * 100, 1)

    return {
        "business_name": name,
        "verdict": verdict,
        "composite_pct": composite_pct,
        "industry": {
            "name": ind.get("name", ""),
            "total": ind_total,
            "max": 30,
            "band": ind_band,
            "is_real_industry": is_real,
            "copy_paste_verified": copy_paste,
            "vetoes": ind_vetoes,
            "passed": ind_pass,
        },
        "offer": offer_res,
        "unit_economics": ue_res,
        "big_idea": bi_res,
        "messaging": msg_res,
        "proof": proof_res,
    }


def render_markdown(results: list) -> str:
    lines = ["# Core Seven Scorecard\n"]
    if len(results) > 1:
        lines.append("## Comparative Multi-Business Ranking\n")
        lines.append("| Rank | Business | Industry (/30) | Vetoes | Offer A (/40) | Offer B (/20) | Cash Mult | Big Idea (/50) | Proof (/20) | Composite | Verdict |")
        lines.append("|---:|---|---:|---|---:|---:|---:|---:|---:|---:|---|")
        for idx, r in enumerate(results, 1):
            ind = r["industry"]
            veto_txt = ", ".join(ind["vetoes"]) if ind["vetoes"] else ("NON-INDUSTRY" if not ind["is_real_industry"] else "None")
            oa = f"{r['offer']['part_a_total']}/40" if r["offer"] else "—"
            ob = f"{r['offer']['part_b_total']}/20" if r["offer"] else "—"
            ue = f"{r['unit_economics']['cash_multiple_x']}x" if r["unit_economics"] else "—"
            bi = f"{r['big_idea']['total']}/50" if r["big_idea"] else "—"
            pr = f"{r['proof']['total']}/20" if r["proof"] else "—"
            lines.append(
                f"| {idx} | {r['business_name']} | {ind['total']}/30 ({ind['band']}) | {veto_txt} | {oa} | {ob} | {ue} | {bi} | {pr} | {r['composite_pct']}% | **{r['verdict']}** |"
            )
        lines.append("")

    for r in results:
        lines.append(f"## {r['business_name']} — Verdict: **{r['verdict']}** ({r['composite_pct']}%)\n")
        ind = r["industry"]
        lines.append(f"- **Industry ({ind['name']}):** `{ind['total']}/30` ({ind['band']}) · Real Industry: `{ind['is_real_industry']}` · Copy-Paste: `{ind['copy_paste_verified']}` · Vetoes: `{ind['vetoes'] or 'None'}`")
        if r["offer"]:
            o = r["offer"]
            lines.append(f"- **Offer Part A:** `{o['part_a_total']}/40` ({o['part_a_band']}, threshold `{o['part_a_threshold_used']}`) · Below 4★: `{o['part_a_below_4'] or 'None'}`")
            lines.append(f"- **Offer Part B:** `{o['part_b_total']}/20` · Standardized OK: `{o['standardized_ok']}` · 5-Yr Relevant OK: `{o['relevant_5yr_ok']}` · Guarantee Violations: `{o['guarantee_violations'] or 'None'}`")
        if r["unit_economics"]:
            u = r["unit_economics"]
            lines.append(f"- **Unit Economics:** `{u['cash_multiple_x']}x` ({u['tier']}) · Gross Margin: `{u['gross_margin_pct']}%` · Within Upfront Budget: `{u['within_upfront_budget']}`")
        if r["big_idea"]:
            b = r["big_idea"]
            lines.append(f"- **Big Idea:** `{b['total']}/50` ({b['band']}, threshold `{b['threshold_used']}`) · Fatal Flaws: `{b['fatal_flaws'] or 'None'}`")
        if r["proof"]:
            p = r["proof"]
            lines.append(f"- **Proof ({p['proof_state']}):** `{p['total']}/20` (`{p['scores']}`)")
        lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Score one or more businesses on Course 1 Core Seven rubrics.")
    parser.add_argument("--input", required=True, help="Path to JSON input file (single object or {candidates: [...]}).")
    parser.add_argument("--markdown-out", help="Optional path to write Markdown scorecard.")
    args = parser.parse_args()

    try:
        with open(args.input, "r", encoding="utf-8") as f:
            raw = json.load(f)
        candidates = raw["candidates"] if "candidates" in raw else [raw]
        results = [score_candidate(c) for c in candidates]
        if len(results) > 1:
            results.sort(key=lambda r: (r["industry"]["passed"], r["composite_pct"], r["industry"]["total"]), reverse=True)
    except Exception as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)

    if args.markdown_out:
        with open(args.markdown_out, "w", encoding="utf-8") as f:
            f.write(render_markdown(results))

    output = {"candidates": results} if len(results) > 1 else results[0]
    print(json.dumps(output, indent=2))
    sys.exit(0)


if __name__ == "__main__":
    main()
