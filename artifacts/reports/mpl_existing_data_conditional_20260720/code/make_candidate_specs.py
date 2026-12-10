#!/usr/bin/env python3
"""Emit the frozen, reversible candidate JSON specs for the model menu.

Each spec = base nominal scalars (from the frozen rebuild model) + class-defining
fixed scalars + a flag for whether the common six-multiplier property update is
applied. The effective scalar for any parameter is class_defining_value *
exp(theta) when the common update touches it, so the mapping is fully reversible.
This script writes inputs; it does not score or fit anything.
"""
from __future__ import annotations

import json
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
CAND = WS / "candidates"
CAND.mkdir(exist_ok=True)

COMMON = ["K_shield_bend", "K_shield_mem", "K_beam_wall", "K_beam_rest", "K_plate_bend", "K_bush_joints"]

SPECS = {
    "B0": dict(fix_feet=True, updatable=False, class_defining={},
               role="no-update baseline (required control)", finalist_eligible=True),
    "B1": dict(fix_feet=True, updatable=True, class_defining={},
               role="property-update control (required)", finalist_eligible=True),
    "B2": dict(fix_feet=True, updatable=True,
               class_defining={"K_shield_att": 0.3, "K_att_ebox": 0.3, "K_att_ebox_rot": 3.0},
               role="documented human D43 split-mount (required human control)", finalist_eligible=True),
    "M1_feet_boundary": dict(fix_feet=False, updatable=True,
               class_defining={"K_feet_springs": 1.0},
               role="genuine physical class: boundary representation", finalist_eligible=True),
    "M2_shield_connectivity": dict(fix_feet=True, updatable=True,
               class_defining={"K_shield_att": 0.5},
               role="genuine physical class: attachment connectivity", finalist_eligible=True),
    "N1_shield_t_half": dict(fix_feet=True, updatable=True,
               class_defining={"K_shield_mem": 0.5, "K_shield_bend": 0.125, "M_m_shield": 0.5},
               role="validity-only negative control", finalist_eligible=False),
    "N2_missing_white_box": dict(fix_feet=True, updatable=True,
               class_defining={"K_att_wbox": 0.0, "M_m_wbox": 0.0},
               role="validity-only negative control", finalist_eligible=False),
    "N3_missing_valve_assembly": dict(fix_feet=True, updatable=True,
               class_defining={"K_valveframe": 0.0, "K_valve_mount": 0.0,
                               "M_m_valveframe": 0.0, "M_m_valvemass": 0.0},
               role="validity-only negative control", finalist_eligible=False),
}


def main() -> int:
    for cid, spec in SPECS.items():
        overlap = sorted(set(spec["class_defining"]) & set(COMMON))
        out = {
            "candidate_id": cid,
            "version": "1.0.0",
            "role": spec["role"],
            "finalist_eligible": spec["finalist_eligible"],
            "fix_feet": spec["fix_feet"],
            "updatable_by_common_property_vector": spec["updatable"],
            "common_property_parameters": COMMON,
            "class_defining_fixed_scalars": spec["class_defining"],
            "class_defining_overlaps_common": overlap,
            "effective_scalar_rule": "effective = class_defining_value(default 1.0) * exp(theta_g) for common params; class-defining-only params are fixed",
            "reversible": True,
            "base": "artifacts/reports/mpl_stand_fem_rebuild_20260611/out/model (nominal_scalars)",
        }
        (CAND / f"{cid}.json").write_text(json.dumps(out, indent=2) + "\n")
    print(f"wrote {len(SPECS)} candidate specs to {CAND}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
