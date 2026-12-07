#!/usr/bin/env python3
"""
Standalone deterministic entry gate for /funnel.

Reads .direction/handoff.json produced by /direction and independently re-verifies:
  1. Schema version ('direction-handoff/v1') and gate.status == 'UNLOCKED'
  2. Industry >=20/30, real industry, copy-paste verified, no <=2 veto on LTV/Reach/Pain/SpendingPower
  3. Offer Part A (>=32/40, or >=28/40 in zero_proof if only perceived_likelihood <4) & Part B (>=14/20, standardized >=4, relevant_5yr >=4)
  4. Unit Economics Day-1 Cash Collection Multiple >=1.0x AND required upfront capital <= cash_budget_upfront
  5. Big Idea >=40/50 (or >=38/50 in zero_proof) AND no <=2 fatal flaw on #1/#2/#5/#8
  6. Proof Gate: verified (evidence >=3 & >=1 asset) OR zero_proof with executable budget-valid Zero-Proof Sprint Plan

Exit codes:
  0 = PASS (unlocked; prints compact handoff summary for /funnel)
  1 = REFUSED (funnel must stop and return user to /direction)
"""
import argparse
import json
import os
import sys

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


def sum_stars(scores: dict, keys: list, label: str, errors: list) -> int:
    if not isinstance(scores, dict):
        errors.append(f"Missing {label} object.")
        return 0
    total = 0
    for k in keys:
        v = scores.get(k)
        if not isinstance(v, int) or isinstance(v, bool) or not (1 <= v <= 5):
            errors.append(f"Invalid or missing {label}.{k} (must be integer 1..5).")
        else:
            total += v
    return total


def validate(handoff: dict) -> tuple[bool, list, dict]:
    errors = []

    if handoff.get("schema_version") != "direction-handoff/v1":
        errors.append(f"Unsupported schema_version: {handoff.get('schema_version')!r} (expected 'direction-handoff/v1').")

    gate = handoff.get("gate") or {}
    if gate.get("status") != "UNLOCKED":
        errors.append(f"Handoff gate status is {gate.get('status')!r}, not 'UNLOCKED'.")
        for fc in gate.get("failed_checks") or []:
            errors.append(f"Upstream /direction failure [{fc.get('gate')}]: {fc.get('reason')}")

    constraints = handoff.get("founder_constraints") or {}
    for k in ("cash_budget_upfront", "monthly_spend_cap", "weekly_hours", "proof_state"):
        if k not in constraints:
            errors.append(f"Missing founder_constraints.{k}.")

    proof_state = constraints.get("proof_state")
    c7 = handoff.get("core_seven") or {}

    # 1. Industry
    ind = c7.get("industry") or {}
    ind_total = sum_stars(ind.get("scores"), INDUSTRY_KEYS, "industry.scores", errors)
    if not ind.get("is_real_industry", False):
        errors.append("Industry failed Non-Industry check (is_real_industry != true).")
    if not ind.get("copy_paste_verified", False):
        errors.append("Industry failed Copy-Paste Fulfillment check.")
    if ind_total < 20:
        errors.append(f"Industry total {ind_total}/30 < 20.")
    for vk in INDUSTRY_VETO_KEYS:
        if isinstance((ind.get("scores") or {}).get(vk), int) and ind["scores"][vk] <= 2:
            errors.append(f"Industry hard veto on {vk} ({ind['scores'][vk]}/5).")

    # 2. Offer
    offer = c7.get("offer") or {}
    oa_scores = offer.get("part_a_scores") or {}
    oa_total = sum_stars(oa_scores, OFFER_A_KEYS, "offer.part_a_scores", errors)
    sub_4 = [k for k in OFFER_A_KEYS if isinstance(oa_scores.get(k), int) and oa_scores[k] < 4 and k != "risk_reversal"]
    oa_min = 28 if (proof_state == "zero_proof" and sub_4 == ["perceived_likelihood"]) else 32
    if oa_total < oa_min:
        errors.append(f"Offer Part A {oa_total}/40 < {oa_min}/40.")

    ob_scores = offer.get("part_b_scores") or {}
    ob_total = sum_stars(ob_scores, OFFER_B_KEYS, "offer.part_b_scores", errors)
    if ob_total < 14:
        errors.append(f"Offer Part B {ob_total}/20 < 14/20.")
    if ob_scores.get("standardized", 0) < 4:
        errors.append("Offer Part B 'standardized' < 4/5.")
    if ob_scores.get("relevant_5yr", 0) < 4:
        errors.append("Offer Part B 'relevant_5yr' < 4/5.")
    guar_policy = str(offer.get("guarantee_policy", "")).lower()
    if "work for free until" in guar_policy:
        errors.append("Offer violates guarantee hygiene: 'work for free until we do'.")
    if offer.get("guarantees_range", False):
        errors.append("Offer violates guarantee hygiene: wide numeric range.")
    if offer.get("guarantees_uncontrolled_outcome", False):
        errors.append("Offer violates guarantee hygiene: uncontrolled outcome guarantee.")

    # 3. Unit Economics & Budget
    ue = c7.get("unit_economics") or {}
    try:
        cash = float(ue["day1_cash_collected"])
        cac = float(ue["estimated_cac"])
        fulfill = float(ue["full_fulfillment_cost"])
        total_cost = cac + fulfill
        mult = (cash / total_cost) if total_cost > 0 else (99.0 if cash > 0 else 0.0)
        if mult < 1.0:
            errors.append(f"Unit Economics Cash Collection Multiple {mult:.2f}x < 1.0x (Tier 1).")
        upfront_needed = float(ue.get("required_upfront_working_capital", total_cost))
        upfront_budget = float(constraints.get("cash_budget_upfront", 0))
        if upfront_needed > upfront_budget:
            errors.append(f"Required upfront capital (${upfront_needed:,.0f}) exceeds cash_budget_upfront (${upfront_budget:,.0f}).")
    except (KeyError, TypeError, ValueError):
        errors.append("Missing or non-numeric unit_economics fields (day1_cash_collected, estimated_cac, full_fulfillment_cost).")
        mult = 0.0

    # 4. Big Idea
    bi = c7.get("big_idea") or {}
    bi_scores = bi.get("scores") or {}
    bi_total = sum_stars(bi_scores, BIG_IDEA_KEYS, "big_idea.scores", errors)
    bi_min = 38 if proof_state == "zero_proof" else 40
    if bi_total < bi_min:
        errors.append(f"Big Idea {bi_total}/50 < {bi_min}/50.")
    for fk in BIG_IDEA_FATAL_KEYS:
        if isinstance(bi_scores.get(fk), int) and bi_scores[fk] <= 2:
            errors.append(f"Big Idea fatal flaw on {fk} ({bi_scores[fk]}/5).")

    # 5. Proof Gate
    proof = c7.get("proof") or {}
    pscores = proof.get("scores") or {}
    if proof_state == "verified":
        if pscores.get("evidence", 0) < 3 or len(proof.get("verified_assets") or []) < 1:
            errors.append("Verified proof state requires evidence >= 3/5 and at least 1 verified asset.")
    elif proof_state == "zero_proof":
        sprint = proof.get("zero_proof_sprint_plan")
        if not isinstance(sprint, dict):
            errors.append("Zero-proof state requires an executable zero_proof_sprint_plan.")
        else:
            if pscores.get("language", 0) < 4:
                errors.append("Zero-proof state requires Tier 1 Language >= 4/5.")
            if len(sprint.get("monster_assets") or []) < 1:
                errors.append("Zero-Proof Sprint Plan must include >= 1 Monster Content Asset.")
            if not sprint.get("fast_proof_mechanism"):
                errors.append("Zero-Proof Sprint Plan missing fast_proof_mechanism.")
            if not sprint.get("timeline_days") or int(sprint["timeline_days"]) <= 0:
                errors.append("Zero-Proof Sprint Plan missing positive timeline_days.")
            if float(sprint.get("total_cost", 1e12)) > float(constraints.get("cash_budget_upfront", 0)):
                errors.append("Zero-Proof Sprint total_cost exceeds cash_budget_upfront.")
    else:
        errors.append(f"Invalid proof_state: {proof_state!r}.")

    # Recommend funnel starting stage
    monthly_cap = float(constraints.get("monthly_spend_cap", 0))
    team_mode = constraints.get("team_mode", "solo_founder")
    needs_bootstrap = (proof_state == "zero_proof") or (monthly_cap < 1500) or (team_mode == "solo_founder")

    summary = {
        "business_name": handoff.get("business_name"),
        "proof_state": proof_state,
        "recommended_starting_stage": "bootstrap_initial" if needs_bootstrap else "target_scale",
        "cash_budget_upfront": constraints.get("cash_budget_upfront"),
        "monthly_spend_cap": constraints.get("monthly_spend_cap"),
        "weekly_hours": constraints.get("weekly_hours"),
        "scores": {
            "industry": f"{ind_total}/30",
            "offer_part_a": f"{oa_total}/40",
            "offer_part_b": f"{ob_total}/20",
            "cash_multiple": f"{mult:.2f}x",
            "big_idea": f"{bi_total}/50",
        },
    }
    return len(errors) == 0, errors, summary


def main():
    parser = argparse.ArgumentParser(description="Validate /direction handoff.json before running /funnel.")
    parser.add_argument("--handoff", required=True, help="Path to .direction/handoff.json.")
    args = parser.parse_args()

    if not os.path.exists(args.handoff):
        print(json.dumps({
            "status": "REFUSED",
            "errors": [f"Handoff file not found: {args.handoff}. Run /direction first."],
        }, indent=2))
        sys.exit(1)

    with open(args.handoff, "r", encoding="utf-8") as f:
        handoff = json.load(f)

    ok, errors, summary = validate(handoff)
    print(json.dumps({
        "status": "PASS" if ok else "REFUSED",
        "summary": summary,
        "errors": errors,
    }, indent=2))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
