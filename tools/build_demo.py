#!/usr/bin/env python3
"""Build verified synthetic positioning dashboard demo at docs/demo/dashboard.html."""
from __future__ import annotations

import pathlib
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "skills" / "peer-anchor" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from pa_core.dashboard import build_dashboard_html, validate_dashboard_html


def build_synthetic_demo() -> pathlib.Path:
    demo_pos = {
        "schema_version": "pa.positioning/1",
        "tool_version": "0.1.0",
        "cohort": {
            "venue_code": "JASA-TM",
            "venue_name": "Journal of the American Statistical Association (Theory and Methods)",
            "venue_kind": "journal",
            "tier_mode": "A",
            "candidate_path": "main.tex",
            "candidate_title": "Minimax Discrepancy Calibration under Misspecified Operator Families (Synthetic Draft)",
            "year_window": [2024, 2026],
            "selected_k": 10,
            "peers": [
                {"title": "Semiparametric Inference for High-Dimensional Operator Calibration", "year": 2025, "similarity_score": 0.612, "source_api": "crossref", "arxiv_v1_pdf_url": "https://arxiv.org/pdf/2501.00001v1.pdf"},
                {"title": "Distribution-Free Prediction Bands under Covariate Shift", "year": 2025, "similarity_score": 0.544, "source_api": "openalex", "arxiv_v1_pdf_url": "https://arxiv.org/pdf/2411.00002v1.pdf"},
                {"title": "Minimax Optimal Nonparametric Regression on Manifolds", "year": 2024, "similarity_score": 0.509, "source_api": "crossref", "arxiv_v1_pdf_url": ""},
                {"title": "Bayesian Inverse Problems with Surrogate Approximation Error", "year": 2025, "similarity_score": 0.487, "source_api": "crossref", "arxiv_v1_pdf_url": "https://arxiv.org/pdf/2409.00004v1.pdf"},
            ],
        },
        "taste_card": {
            "historical_base_rate": 0.12,
            "historical_base_rate_source": "ASA JASA editorial reports (~10-14% overall acceptance)",
            "typical_pages_iqr": [22, 36],
            "peer_real_data_prevalence": 0.90,
            "peer_theory_prevalence": 0.90,
            "peer_repro_mention_prevalence": 0.80,
            "candidate_scope_alignment_percentile": 64.0,
            "candidate_features": {
                "estimated_main_pages": 28.5,
                "theorem_family_count": 4,
                "has_real_data_signal": False,
                "has_reproducibility_signal": True,
            },
        },
        "veto_flags": [
            {
                "flag_id": "VETO_SCOPE_FIT",
                "severity": "low",
                "status": "clear",
                "detail": "Topical alignment sits within the matched JASA-TM cohort envelope (64th percentile).",
            },
            {
                "flag_id": "VETO_MISSING_APPLICATION",
                "severity": "high",
                "status": "flagged",
                "detail": "JASA-TM routinely expects a substantive real-data application (present in 90% of matched peers), which was not detected in the draft.",
            },
        ],
        "standing": {
            "tier_mode": "A",
            "k_peers": 10,
            "positioning_band": "Within Matched Accepted Cohort IQR (Competitive — Action Needed on Empirical Veto)",
            "safe_toy_warning": False,
            "scientific_value": {"peer_win_fraction": 0.70, "equiv_wins": "7.0/10", "jeffreys_90_ci": [0.436, 0.887], "permutation_spread": 0.10},
            "evidence_credibility": {"peer_win_fraction": 0.433, "equiv_wins": "4.3/10", "jeffreys_90_ci": [0.201, 0.688], "permutation_spread": 0.10},
            "composite_standing": {"peer_win_fraction": 0.552, "jeffreys_90_ci": [0.301, 0.785]},
            "calibrated_conference_probability": None,
            "bottlenecks": [
                {
                    "bottleneck_id": "BN-01",
                    "impact_weight": 1.0,
                    "against_peer": "Semiparametric Inference for High-Dimensional Operator Calibration",
                    "objection": "All empirical results are synthetic Gaussian/t4 simulations; JASA T&M referees expect a real physical or scientific case study demonstrating failure of uncalibrated plug-in estimation.",
                    "defense_gap": "UNRESOLVED (Section 5 contains synthetic designs only).",
                    "counterfactual_fix": "Add a substantive real-data case study or re-route submission to AoS / Bernoulli / SIAM-JUQ where theory-plus-simulation is normative.",
                },
                {
                    "bottleneck_id": "BN-02",
                    "impact_weight": 0.5,
                    "against_peer": "Distribution-Free Prediction Bands under Covariate Shift",
                    "objection": "Theorem 2 proves a pointwise upper bound in theta without showing whether the remainder term is uniform over compact subsets.",
                    "defense_gap": "Lemma B.2 bounds pointwise bias only.",
                    "counterfactual_fix": "Either prove uniform entropy control over Theta_0 or explicitly scope Theorem 2 and Section 1 to pointwise convergence.",
                },
            ],
        },
    }
    html = build_dashboard_html(demo_pos)
    errs = validate_dashboard_html(html)
    if errs:
        raise RuntimeError(f"Demo validation failed: {errs}")
    out = REPO_ROOT / "docs" / "demo" / "dashboard.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    return out


if __name__ == "__main__":
    p = build_synthetic_demo()
    print(f"Built verified synthetic positioning dashboard: {p}")
