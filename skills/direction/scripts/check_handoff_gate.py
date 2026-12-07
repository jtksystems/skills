#!/usr/bin/env python3
"""
Deterministic hard handoff gate for /direction -> /funnel.

Validates ALL 5 mandatory conditions before writing .direction/handoff.json:
  1. Industry Pass (>=20/30, real industry, copy-paste verified, no 1-2 veto on LTV/Reach/Pain/SpendingPower)
  2. Offer Pass (Part A >=32/40 or >=28/40 in zero_proof if only perceived_likelihood <4;
     Part B >=14/20 with standardized >=4 and relevant_5yr >=4; zero banned guarantee patterns)
  3. Unit Economics & Budget Pass (Day-1 Cash Collection >=1.0x AND upfront capital <= cash_budget_upfront)
  4. Big Idea Pass (>=40/50 or >=38/50 in zero_proof AND zero fatal flaws on #1/#2/#5/#8)
  5. Proof Gate Pass (verified proof with evidence >=3 & >=1 asset, OR zero_proof with executable
     budget-valid Zero-Proof Sprint Plan: language >=4, >=1 monster asset, mechanism, timeline, cost <= upfront budget)

Exit codes:
  0 = UNLOCKED (valid handoff.json written)
  1 = BLOCKED  (handoff.json written with gate.status="BLOCKED" and exact remediation reasons)
"""
import argparse
import datetime
import json
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)
import score_direction  # noqa: E402

SCHEMA_VERSION = "direction-handoff/v1"
VALIDATOR_VERSION = "1.0.0"


def evaluate_gate(data: dict) -> tuple[dict, bool]:
    scored = score_direction.score_candidate(data)
    constraints = data.get("founder_constraints", {})
    c7 = data.get("core_seven", data)
    failures = []

    # Required constraint fields ("work with what you've got")
    for req_key in ("cash_budget_upfront", "monthly_spend_cap", "weekly_hours", "proof_state"):
        if req_key not in constraints:
            failures.append({
                "gate": "constraints",
                "reason": f"Missing founder_constraints.{req_key}. Query real budget, time, and proof state before gating.",
            })

    # 1. Industry Gate
    ind = scored["industry"]
    if not ind["is_real_industry"]:
        failures.append({
            "gate": "industry",
            "reason": f"'{ind['name']}' is classified as a Non-Industry. Narrow to a homogeneous real industry with copy-paste fulfillment.",
        })
    if not ind["copy_paste_verified"]:
        failures.append({
            "gate": "industry",
            "reason": "Copy-Paste Fulfillment test failed across workstreams (Research, Ads, Funnel, Sales Support, Measurement).",
        })
    if ind["total"] < 20:
        failures.append({
            "gate": "industry",
            "reason": f"Industry score {ind['total']}/30 is below the 20/30 floor ({ind['band']}). Issue KILL/PIVOT.",
        })
    if ind["vetoes"]:
        failures.append({
            "gate": "industry",
            "reason": f"Industry hard veto triggered (score <=2) on: {', '.join(ind['vetoes'])}.",
        })

    # 2. Offer Gate
    offer = scored["offer"]
    if not offer:
        failures.append({"gate": "offer", "reason": "Missing core_seven.offer scorecard."})
    else:
        if offer["part_a_total"] < offer["part_a_threshold_used"]:
            failures.append({
                "gate": "offer_part_a",
                "reason": f"Offer Part A score {offer['part_a_total']}/40 is below {offer['part_a_threshold_used']}/40. Below-4 categories: {offer['part_a_below_4']}.",
            })
        if offer["part_b_total"] < 14:
            failures.append({
                "gate": "offer_part_b",
                "reason": f"Offer Part B score {offer['part_b_total']}/20 is below 14/20.",
            })
        if not offer["standardized_ok"]:
            failures.append({
                "gate": "offer_part_b",
                "reason": "Offer Part B 'standardized' < 4/5. Front-end offer must be standardized (move custom work to back-end upsells).",
            })
        if not offer["relevant_5yr_ok"]:
            failures.append({
                "gate": "offer_part_b",
                "reason": "Offer Part B 'relevant_5yr' < 4/5. Avoid building on a fleeting trend.",
            })
        for gv in offer["guarantee_violations"]:
            failures.append({"gate": "offer_guarantee", "reason": gv})

    # 3. Unit Economics & Budget Gate
    ue = scored["unit_economics"]
    if not ue:
        failures.append({"gate": "unit_economics", "reason": "Missing core_seven.unit_economics."})
    else:
        if ue["cash_multiple_x"] < 1.0:
            failures.append({
                "gate": "unit_economics",
                "reason": f"Day-1 Cash Collection Multiple is {ue['cash_multiple_x']}x (Tier 1: Losing Money). Must reach >=1.0x upfront cash collected.",
            })
        if not ue["within_upfront_budget"]:
            failures.append({
                "gate": "budget_fit",
                "reason": f"Required upfront capital (${ue['required_upfront_working_capital']:,.0f}) exceeds founder upfront cash budget (${float(constraints.get('cash_budget_upfront', 0)):,.0f}). Work with what you've got.",
            })

    # 4. Big Idea Gate
    bi = scored["big_idea"]
    if not bi:
        failures.append({"gate": "big_idea", "reason": "Missing core_seven.big_idea."})
    else:
        if bi["total"] < bi["threshold_used"]:
            failures.append({
                "gate": "big_idea",
                "reason": f"Big Idea score {bi['total']}/50 is below {bi['threshold_used']}/50.",
            })
        if bi["fatal_flaws"]:
            failures.append({
                "gate": "big_idea",
                "reason": f"Big Idea fatal flaw (score <=2) on: {', '.join(bi['fatal_flaws'])}. Rewrite required.",
            })

    # 5. Proof Gate (Verified OR Executable Budget-Valid Zero-Proof Sprint Plan)
    proof_raw = c7.get("proof")
    proof_state = constraints.get("proof_state")
    if not proof_raw:
        failures.append({"gate": "proof", "reason": "Missing core_seven.proof."})
    else:
        pscores = proof_raw.get("scores", {})
        if proof_state == "verified":
            assets = proof_raw.get("verified_assets") or []
            if pscores.get("evidence", 0) < 3 or len(assets) < 1:
                failures.append({
                    "gate": "proof",
                    "reason": "proof_state is 'verified' but evidence < 3/5 or verified_assets is empty. Provide verified assets or switch to zero_proof with a Zero-Proof Sprint Plan.",
                })
        elif proof_state == "zero_proof":
            sprint = proof_raw.get("zero_proof_sprint_plan")
            if not isinstance(sprint, dict):
                failures.append({
                    "gate": "zero_proof_sprint",
                    "reason": "proof_state is 'zero_proof' but zero_proof_sprint_plan is missing. Refusing handoff until a budget-valid proof strategy is locked in.",
                })
            else:
                if pscores.get("language", 0) < 4:
                    failures.append({
                        "gate": "zero_proof_sprint",
                        "reason": f"Tier 1 Proof (Language) is {pscores.get('language', 0)}/5; zero-proof mode requires Language >= 4/5 via verbatim ICP research.",
                    })
                monsters = sprint.get("monster_assets") or []
                if len(monsters) < 1:
                    failures.append({
                        "gate": "zero_proof_sprint",
                        "reason": "Zero-Proof Sprint Plan must scope at least 1 Tier 2 Monster Content Asset (audit, unedited build walkthrough, or playbook/course).",
                    })
                if not sprint.get("fast_proof_mechanism"):
                    failures.append({
                        "gate": "zero_proof_sprint",
                        "reason": "Zero-Proof Sprint Plan must specify a concrete fast_proof_mechanism.",
                    })
                if not sprint.get("timeline_days") or int(sprint["timeline_days"]) <= 0:
                    failures.append({
                        "gate": "zero_proof_sprint",
                        "reason": "Zero-Proof Sprint Plan must define a positive timeline_days.",
                    })
                sprint_cost = float(sprint.get("total_cost", 1e12))
                upfront_budget = float(constraints.get("cash_budget_upfront", 0))
                if sprint_cost > upfront_budget:
                    failures.append({
                        "gate": "zero_proof_sprint_budget",
                        "reason": f"Zero-Proof Sprint total_cost (${sprint_cost:,.0f}) exceeds founder cash_budget_upfront (${upfront_budget:,.0f}).",
                    })
        else:
            failures.append({
                "gate": "proof",
                "reason": f"Invalid proof_state '{proof_state}'. Must be 'verified' or 'zero_proof'.",
            })

    unlocked = len(failures) == 0
    handoff = {
        "schema_version": SCHEMA_VERSION,
        "business_name": scored["business_name"],
        "mode_executed": data.get("mode_executed", "evaluate_current"),
        "teach_mode": bool(data.get("teach_mode", False)),
        "founder_constraints": constraints,
        "core_seven": c7,
        "computed_scores": scored,
        "verification": data.get("verification", {}),
        "gate": {
            "status": "UNLOCKED" if unlocked else "BLOCKED",
            "failed_checks": failures,
            "computed_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "validator_version": VALIDATOR_VERSION,
        },
    }
    return handoff, unlocked


def main():
    parser = argparse.ArgumentParser(description="Validate /direction handoff gate and emit handoff.json.")
    parser.add_argument("--input", required=True, help="Path to /direction candidate JSON file.")
    parser.add_argument("--out", required=True, help="Output path for handoff.json.")
    args = parser.parse_args()

    try:
        with open(args.input, "r", encoding="utf-8") as f:
            data = json.load(f)
        handoff, unlocked = evaluate_gate(data)
    except Exception as e:
        print(json.dumps({"status": "ERROR", "error": str(e)}), file=sys.stderr)
        sys.exit(1)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(handoff, f, indent=2)

    print(json.dumps({
        "status": handoff["gate"]["status"],
        "handoff_path": os.path.abspath(args.out),
        "verdict": handoff["computed_scores"]["verdict"],
        "failed_check_count": len(handoff["gate"]["failed_checks"]),
        "failed_checks": handoff["gate"]["failed_checks"],
    }, indent=2))
    sys.exit(0 if unlocked else 1)


if __name__ == "__main__":
    main()
