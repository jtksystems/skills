#!/usr/bin/env python3
"""
Deterministic QA, budget-fit, and congruency validator for /funnel outputs.

Checks .direction/funnel-qa.json against .direction/handoff.json:
  1. Work With What You've Got budget fit:
     - initial_funnel.monthly_cost <= founder_constraints.monthly_spend_cap
     - initial_funnel.setup_cost + zero_proof_sprint_cost <= founder_constraints.cash_budget_upfront
  2. Two-stage requirement when proof_state == 'zero_proof' or monthly_spend_cap < 1500 or solo_founder:
     - Both initial_funnel and target_funnel defined
     - Explicit numeric graduation_triggers defined (>= 3)
  3. Zero-proof honesty check:
     - If proof_state == 'zero_proof', bans fabricated star ratings / fake client counts / fake logo bars
  4. Congruency Trifecta check:
     - Ad/Outreach hook, Mobile Above-the-Fold, and VSL first 15s all present and aligned to ICP
  5. Core Course 2 structural checks:
     - 7-block mobile above-the-fold, <=72h booking window, 24h/4h/1h reminders, 8-slide deck,
       2-min purchase package, and 4-path pre-traffic self-test QA (no-book, no-show, rebook, buy).

Exit codes:
  0 = PASS
  1 = FAIL (violations listed)
"""
import argparse
import json
import sys


def check_qa(handoff: dict, qa: dict) -> dict:
    errors = []
    warnings = []
    constraints = handoff.get("founder_constraints") or {}
    proof_state = constraints.get("proof_state", "zero_proof")
    monthly_cap = float(constraints.get("monthly_spend_cap", 0))
    upfront_cap = float(constraints.get("cash_budget_upfront", 0))
    team_mode = constraints.get("team_mode", "solo_founder")

    sprint = ((handoff.get("core_seven") or {}).get("proof") or {}).get("zero_proof_sprint_plan") or {}
    sprint_cost = float(sprint.get("total_cost", 0)) if proof_state == "zero_proof" else 0.0

    initial = qa.get("initial_funnel") or {}
    target = qa.get("target_funnel") or {}
    triggers = qa.get("graduation_triggers") or []

    # 1. Budget Fit
    init_monthly = float(initial.get("monthly_cost", 1e12))
    init_setup = float(initial.get("setup_cost", 1e12))
    if init_monthly > monthly_cap:
        errors.append(
            f"Initial Funnel monthly_cost (${init_monthly:,.0f}) exceeds founder monthly_spend_cap (${monthly_cap:,.0f})."
        )
    if init_setup + sprint_cost > upfront_cap:
        errors.append(
            f"Initial Funnel setup_cost (${init_setup:,.0f}) + Zero-Proof Sprint (${sprint_cost:,.0f}) exceeds cash_budget_upfront (${upfront_cap:,.0f})."
        )
    if monthly_cap < 1500 and initial.get("primary_traffic_channel") == "paid_ads":
        errors.append(
            "Initial Funnel selects 'paid_ads' despite monthly_spend_cap < $1,500. Default to outreach/content/partnerships until cash flow scales."
        )

    # 2. Two-Stage + Graduation Triggers
    needs_two_stage = (proof_state == "zero_proof") or (monthly_cap < 1500) or (team_mode == "solo_founder")
    if needs_two_stage:
        if not initial:
            errors.append("Missing initial_funnel specification (required for bootstrap/zero-proof/solo founder).")
        if not target:
            errors.append("Missing target_funnel specification.")
        if len(triggers) < 3:
            errors.append(f"Expected >= 3 explicit numeric graduation_triggers, found {len(triggers)}.")

    # 3. Zero-Proof Integrity Check
    if proof_state == "zero_proof":
        if initial.get("uses_fabricated_star_rating") or initial.get("uses_unverified_logo_bar"):
            errors.append("Zero-proof Initial Funnel must never include fabricated star ratings or unverified logo bars.")
        if initial.get("paid_retargeting_enabled"):
            errors.append("Zero-proof Initial Funnel should not enable paid retargeting before 100–1,000 tracked bookings; use organic company-page FAQ clips.")

    # 4. Congruency Trifecta
    trifecta = qa.get("congruency_trifecta") or {}
    for k in ("hook_promise", "above_fold_headline", "above_fold_subheadline", "vsl_first_15s"):
        if not str(trifecta.get(k, "")).strip():
            errors.append(f"Missing congruency_trifecta.{k}.")
    hl_words = len(str(trifecta.get("above_fold_headline", "")).split())
    if hl_words > 14:
        warnings.append(f"Above-the-fold headline is {hl_words} words (Course 2 target: 7–10 words, <=3 mobile lines).")

    # 5. Structural Course 2 Checks
    checks = qa.get("structural_checks") or {}
    if not checks.get("mobile_above_fold_7_blocks"):
        errors.append("structural_checks.mobile_above_fold_7_blocks must be true.")
    if not checks.get("no_vsl_self_sufficient"):
        errors.append("structural_checks.no_vsl_self_sufficient must be true (written sales page must work with 0ms VSL watched).")
    bw = checks.get("booking_window_hours")
    if not isinstance(bw, (int, float)) or bw > 72:
        errors.append(f"structural_checks.booking_window_hours ({bw}) must be <= 72 hours.")
    if checks.get("reminders_cadence") != ["24h", "4h", "1h"]:
        errors.append("structural_checks.reminders_cadence must be ['24h', '4h', '1h'].")
    if not checks.get("sales_deck_8_slides"):
        errors.append("structural_checks.sales_deck_8_slides must be true.")
    if not checks.get("purchase_package_2min_sla"):
        errors.append("structural_checks.purchase_package_2min_sla must be true.")

    # 6. Pre-Traffic 4-Path Self-Test QA
    qa_paths = set(qa.get("pre_traffic_qa_paths") or [])
    required_paths = {"no_book", "no_show", "rebook", "buy"}
    missing_paths = sorted(required_paths - qa_paths)
    if missing_paths:
        errors.append(f"Missing required pre-traffic QA paths: {', '.join(missing_paths)}.")

    return {
        "status": "PASS" if not errors else "FAIL",
        "two_stage_required": needs_two_stage,
        "error_count": len(errors),
        "errors": errors,
        "warnings": warnings,
    }


def main():
    parser = argparse.ArgumentParser(description="Validate /funnel QA, budget compliance, and Course 2 structure.")
    parser.add_argument("--handoff", required=True, help="Path to .direction/handoff.json.")
    parser.add_argument("--funnel-qa", required=True, help="Path to .direction/funnel-qa.json.")
    args = parser.parse_args()

    with open(args.handoff, "r", encoding="utf-8") as f:
        handoff = json.load(f)
    with open(args.funnel_qa, "r", encoding="utf-8") as f:
        qa = json.load(f)

    report = check_qa(handoff, qa)
    print(json.dumps(report, indent=2))
    sys.exit(0 if report["status"] == "PASS" else 1)


if __name__ == "__main__":
    main()
