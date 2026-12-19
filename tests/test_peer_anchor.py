"""Unit and integration tests for peer-anchor similarity, blinding, broker, stats, taste card, CLI, and dashboard."""
from __future__ import annotations

import json
import pathlib
import sys

import pytest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "skills" / "peer-anchor" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import pa_core.fetchers as fetchers_mod
import peer_anchor_cli as cli_mod
from pa_core.blinding import create_blinded_cohort, scrub_identifying_markers
from pa_core.broker import (
    build_stage_a_tasks,
    build_stage_b_tasks,
    build_stage_c_duel_tasks,
    select_stratified_anchors,
    validate_stage_a_responses,
    validate_stage_b_responses,
    validate_stage_c_responses,
    verify_quote_in_source,
)
from pa_core.dashboard import build_dashboard_html, export_bottlenecks_to_workbench, validate_dashboard_html
from pa_core.similarity import rank_and_select_mmr
from pa_core.stats import compare_frozen_cohort_runs, jeffreys_interval, summarize_rankings_and_duels
from pa_core.taste_card import compute_taste_card_and_vetoes
from pa_core.venues import get_venue, load_tier_c_calibrator


def test_mmr_deduplicates_self_match_and_collaborative_nsf_twins():
    pool = [
        {"id": "1", "title": "Minimax Operator Calibration in Hilbert Spaces", "authors": ["Alice Smith"], "abstract": "Calibration in RKHS."},
        {"id": "2", "title": "Collaborative Research: Semiparametric Surrogate Calibration", "authors": ["Bob Lee"], "abstract": "Surrogate UQ calibration."},
        {"id": "3", "title": "Semiparametric Surrogate Calibration", "authors": ["Carol Wu"], "abstract": "Surrogate UQ calibration twin."},
        {"id": "4", "title": "Conformal Prediction under Covariate Shift", "authors": ["Dan Kim"], "abstract": "Distribution-free coverage."},
    ]
    sel = rank_and_select_mmr(
        candidate_title="Minimax Operator Calibration in Hilbert Spaces",
        candidate_text="We study operator calibration and surrogate uncertainty quantification.",
        pool=pool,
        k=5,
    )
    ids = [p["id"] for p in sel]
    assert "1" not in ids
    assert not ("2" in ids and "3" in ids)
    assert len(sel) == 2


def test_blinding_strips_preamble_comments_grant_ids_and_normalizes_modality():
    raw = (
        "\\documentclass[12pt]{article}\n"
        "\\usepackage{amsmath,natbib}\n"
        "\\newcommand{\\SecretMacro}{1}\n"
        "\\title{Fast Calibration}\n"
        "\\author{Jane Doe \\thanks{Supported by NSF DMS-2345678 and NIH R01GM123456} \\and John Roe}\n"
        "\\begin{document}\n"
        "% Hidden author TODO comment by Jane Doe\n"
        "\\begin{abstract}\n"
        "Contact jane@princeton.edu or https://github.com/janedoe/fast-cal under Grant No. CCF-9876543.\n"
        "Accepted at ICLR 2025. arXiv:2501.12345v2.\n"
        "\\end{abstract}\n"
        "\\section{Method}\n"
        "We minimize \\textbf{penalized} squared error over the simulator grid " + ("with finite-sample guarantees " * 180) + "\n"
        "\\section*{Acknowledgments}\nWe thank our colleagues.\n"
        "\\end{document}\n"
    )
    clean, n_red = scrub_identifying_markers(raw, extra_redact_terms=["Jane Doe"])
    assert n_red >= 5
    assert "\\documentclass" not in clean
    assert "SecretMacro" not in clean
    assert "Hidden author TODO" not in clean
    assert "DMS-2345678" not in clean
    assert "R01GM123456" not in clean
    assert "CCF-9876543" not in clean
    assert "jane@princeton.edu" not in clean
    assert "github.com/janedoe" not in clean
    assert "arXiv:2501.12345" not in clean
    assert "We thank our colleagues" not in clean
    assert "\\section" not in clean

    peers = [
        {"id": f"P{i}", "title": f"Peer Paper {i}", "authors": [f"Author {i}"], "abstract": "Statistical estimation method " * 35}
        for i in range(1, 7)
    ]
    packets, sealed = create_blinded_cohort("Candidate Title", raw, peers, seed=42)
    assert len(packets) == 7
    assert sealed["candidate_slot"] in {d["doc_id"] for d in packets}
    # Modality & length symmetry: candidate packet must be capped near peer abstract length, not 5,000+ chars!
    cand_pkt = next(p for p in packets if p["doc_id"] == sealed["candidate_slot"])
    assert cand_pkt["char_length"] <= 2000
    for pkt in packets:
        assert "internal_key" not in pkt
        assert "CANDIDATE" not in json.dumps(pkt)


def test_zero_outbound_candidate_leak_and_usable_text_filter(monkeypatch: pytest.MonkeyPatch, tmp_path: pathlib.Path):
    captured_urls: list[str] = []

    def fake_get_json(url: str, timeout: int = 20) -> dict:
        captured_urls.append(url)
        # Return 4 usable awards (>=200 chars) and 3 title-only awards (<200 chars)
        awards = []
        distinct_titles = [
            "Nonparametric Operator Inference in Hilbert Spaces",
            "Semiparametric Conformal Prediction under Drift",
            "Bayesian Surrogate Discrepancy Quantification",
            "Adaptive Minimax Spline Estimation for PDEs",
        ]
        for i, dt_title in enumerate(distinct_titles, start=1):
            awards.append(
                {
                    "id": f"240000{i}",
                    "title": dt_title,
                    "date": "05/01/2025",
                    "pdPIName": f"Investigator {i}",
                    "abstractText": ("We develop minimax statistical methodology for inverse operator problems with rigorous uncertainty quantification. " * 3),
                }
            )
        for j in range(5, 8):
            awards.append({"id": f"240000{j}", "title": f"Short Metadata Entry {j}", "date": "05/01/2025", "abstractText": "Too short."})
        return {"response": {"award": awards}}

    monkeypatch.setattr(fetchers_mod, "_http_get_json", fake_get_json)

    secret_token = "ZyzzxQuantumSecretToken"
    draft_fp = tmp_path / "secret_proposal.tex"
    draft_fp.write_text(
        f"\\title{{{secret_token} Estimators}}\nWe study {secret_token} operator inference under misspecification.\n",
        encoding="utf-8",
    )
    _, nsf_meta = get_venue("NSF-DMS-STAT")
    cohort = fetchers_mod.build_matched_cohort(
        candidate_path=draft_fp,
        venue_code="NSF-DMS-STAT",
        venue_meta=nsf_meta,
        k=10,
        resolve_arxiv=False,
    )
    assert len(captured_urls) >= 1
    for u in captured_urls:
        assert secret_token.lower() not in u.lower()
        assert "keyword=" not in u  # zero auto-extracted keywords when --topic omitted!
    # Only the 4 usable-text awards survive -> automatically downgraded to Tier D (< 6 peers), basename-only candidate_path!
    assert cohort["selected_k"] == 4
    assert cohort["tier_mode"] == "D"
    assert cohort["candidate_path"] == "secret_proposal.tex"


def test_end_to_end_broker_tier_a_vs_tier_c_and_zero_leak_duels():
    _, jasa_meta = get_venue("JASA-TM")
    ms_code, ms_meta = get_venue("Management Science", allow_remote_lookup=False)
    assert ms_code == "MANAGEMENT-SCIENCE" and ms_meta["issn"] == "0025-1909"
    _, iclr_meta = get_venue("ICLR")
    _, neurips_meta = get_venue("NEURIPS")
    # NEURIPS must default to Tier A (only ICLR has the OpenReview-validated Tier C calibrator)
    assert neurips_meta["tier_mode"] == "A"
    assert iclr_meta["tier_mode"] == "C"

    peers = [
        {
            "id": f"P{i}",
            "title": f"Peer Study {i} on Nonparametric Calibration",
            "year": 2025,
            "authors": [f"Researcher {i}"],
            "abstract": (
                "We study real-data case study applications and prove Theorem 1 with reproducible code "
                "and finite-sample minimax bounds across clinical and physical benchmarks. " * 2
            ),
        }
        for i in range(1, 7)
    ]
    cand_txt = (
        "\\section{Introduction}\nWe study nonparametric calibration estimators with finite-sample bounds.\n"
        "\\begin{theorem}\nUnder Assumption 1, the estimator converges at rate n^{-1/3}.\n\\end{theorem}\n"
        "\\section{Simulations}\nWe run 500 Monte Carlo replications across three synthetic designs.\n"
    )
    cohort = {
        "venue_code": "JASA-TM",
        "venue_name": jasa_meta["name"],
        "venue_kind": "journal",
        "tier_mode": "A",
        "candidate_path": "main.tex",
        "candidate_sha256": "a" * 64,
        "cohort_sha256": "b" * 64,
        "candidate_title": "Synthetic-Only Calibration Draft",
        "year_window": [2024, 2026],
        "selected_k": 6,
        "peers": peers,
    }
    tc, vetoes = compute_taste_card_and_vetoes(cand_txt, cohort, jasa_meta)
    flagged_ids = {v["flag_id"] for v in vetoes if v["status"] == "flagged"}
    assert "VETO_MISSING_APPLICATION" in flagged_ids

    packets, sealed = create_blinded_cohort("Synthetic-Only Calibration Draft", cand_txt, peers, seed=7)
    b_map = {d["doc_id"]: d for d in packets}
    cand_slot = sealed["candidate_slot"]
    doc_ids = sorted(b_map.keys())

    assert verify_quote_in_source("nonparametric calibration estimators with finite-sample bounds", b_map[cand_slot]["blinded_text"])
    assert not verify_quote_in_source("too short", b_map[cand_slot]["blinded_text"])
    assert not verify_quote_in_source("quantum topological transformer genomics", b_map[cand_slot]["blinded_text"])

    tasks_a = build_stage_a_tasks(packets, jasa_meta["name"], "journal")
    resp_a = {
        t["task_id"]: {
            "doc_id": t["doc_id"],
            "problem": "Calibration estimation",
            "central_contribution": "Finite-sample rate bound",
            "assumptions_or_scope": ["Assumption 1"],
            "theoretical_evidence": ["Theorem 1"],
            "empirical_evidence": ["Simulations"],
            "limitations": [],
            "verbatim_quotes": [],
            "recognized_identity_guess": None,
        }
        for t in tasks_a
    }
    skeletons, _ = validate_stage_a_responses(resp_a, b_map)

    tasks_b = build_stage_b_tasks(skeletons, jasa_meta["name"], "journal", permutations=3, seed=7)
    other_slots = [d for d in doc_ids if d != cand_slot]
    resp_b = {}
    for tb in tasks_b:
        if tb["aspect"] == "value":
            resp_b[tb["task_id"]] = {"ranking": other_slots + [cand_slot]}
        else:
            resp_b[tb["task_id"]] = {"ranking": [cand_slot] + other_slots}

    val_b = validate_stage_b_responses(tasks_b, resp_b, set(doc_ids))
    anchors = select_stratified_anchors({s: float(i) for i, s in enumerate(other_slots, 1)}, max_anchors=2)
    tasks_c, duel_key = build_stage_c_duel_tasks(cand_slot, anchors, b_map, jasa_meta["name"], seed=7)
    sealed["stage_c_duels"] = duel_key

    # Zero-leak verify: public tasks_c must NEVER contain anchor_slot or orientation!
    for tc_task in tasks_c:
        assert "anchor_slot" not in tc_task
        assert "orientation" not in tc_task

    resp_c = {}
    for tc_task in tasks_c:
        tid = tc_task["task_id"]
        anc = duel_key[tid]["anchor_slot"]
        w = tc_task["slot_first"] if anc == anchors[0] else anc
        resp_c[tid] = {
            "winner": w,
            f"objection_against_{cand_slot}": "Missing real-data validation </script><script>alert(1)</script>",
            f"defense_for_{cand_slot}": "UNRESOLVED",
            f"objection_against_{anc}": "Minor constant",
            f"defense_for_{anc}": "Proved in Lemma 2",
            "decisive_factor": "Add real physical benchmark.",
        }

    # Invalid winner ("TIE") must raise ValueError in validate_stage_c_responses!
    bad_resp_c = json.loads(json.dumps(resp_c))
    bad_resp_c[tasks_c[0]["task_id"]]["winner"] = "TIE"
    with pytest.raises(ValueError, match="Invalid Stage C winner"):
        validate_stage_c_responses(tasks_c, bad_resp_c)

    val_c = validate_stage_c_responses(tasks_c, resp_c)

    # Tier A (JASA-TM): safe_toy_warning True, probability MUST BE None!
    st_a = summarize_rankings_and_duels(cand_slot, val_b, tasks_c, val_c, sealed, jasa_meta, tier_mode="A")
    assert st_a["safe_toy_warning"] is True
    assert st_a["calibrated_conference_probability"] is None
    assert st_a["pairwise_arbitration"]["antisymmetric_win_rate"] == 0.25
    assert len(st_a["bottlenecks"]) == 2

    # Tier C (ICLR): calibrated_conference_probability uses symmetric Borda input (0.5 * (0.0 + 1.0) = 0.50)!
    st_c = summarize_rankings_and_duels(
        cand_slot, val_b, tasks_c, val_c, sealed, iclr_meta, tier_mode="C", calibrator=load_tier_c_calibrator()
    )
    assert st_c["calibrated_conference_probability"] is not None
    assert st_c["calibrated_conference_probability"]["borda_win_share_input"] == 0.5
    assert 0.01 < st_c["calibrated_conference_probability"]["p_accept"] < 0.99

    # Dashboard sanitization & XSS check
    pos_obj = {"cohort": cohort, "taste_card": tc, "veto_flags": vetoes, "standing": st_a}
    html = build_dashboard_html(pos_obj)
    assert "</script><script>" not in html
    assert validate_dashboard_html(html) == []

    wb_export = export_bottlenecks_to_workbench(pos_obj)
    assert wb_export["schema_version"] == "aw.review/1"
    assert wb_export["sources"][0]["sha256"] == "a" * 64
    assert len(wb_export["proposals"]) >= 3

    # Frozen-cohort delta check & cross-venue rejection
    pos_v2 = json.loads(json.dumps(pos_obj))
    pos_v2["standing"]["evidence_credibility"]["peer_win_fraction"] = 0.85
    pos_v2["standing"]["bottlenecks"] = []
    delta = compare_frozen_cohort_runs(pos_obj, pos_v2)
    assert delta["cohort_frozen"] is True
    assert delta["resolved_objections_count"] == 2

    pos_other_venue = json.loads(json.dumps(pos_v2))
    pos_other_venue["cohort"]["venue_code"] = "AOS"
    with pytest.raises(ValueError, match="different venues"):
        compare_frozen_cohort_runs(pos_obj, pos_other_venue)


def test_cli_freeze_from_and_custom_local_venue(tmp_path: pathlib.Path):
    peers_dir = tmp_path / "local_peers"
    peers_dir.mkdir()
    local_titles = [
        "Asymptotic Normality of Penalized Sieve Estimators",
        "Doubly Robust Causal Calibration for Longitudinal Cohorts",
        "Minimax Functional Regression over Reproducing Spaces",
        "High-Dimensional Covariance Thresholding under Dependence",
        "Empirical Bayes Shrinkage for Heterogeneous Spatial Trials",
        "Distribution-Free Quantile Bands for Time-to-Event Outcomes",
    ]
    for i, l_title in enumerate(local_titles, start=1):
        (peers_dir / f"peer_{i}.tex").write_text(
            f"\\title{{{l_title}}}\n"
            + ("We establish asymptotic normality and demonstrate real-data performance on benchmark datasets. " * 5),
            encoding="utf-8",
        )
    v1_tex = tmp_path / "draft_v1.tex"
    v1_tex.write_text("\\title{Draft V1}\nWe study semiparametric inference with synthetic simulations.\n", encoding="utf-8")
    v2_tex = tmp_path / "draft_v2.tex"
    v2_tex.write_text("\\title{Draft V2}\nWe study semiparametric inference with clinical real-data validation.\n", encoding="utf-8")

    out_v1 = tmp_path / "run_v1"
    out_v2 = tmp_path / "run_v2"
    rc1 = cli_mod.main(
        [
            "fetch-cohort",
            "--candidate",
            str(v1_tex),
            "--venue",
            "STAT-SINICA",
            "--custom-name",
            "Statistica Sinica",
            "--custom-kind",
            "journal",
            "--base-rate",
            "0.16",
            "--local-dir",
            str(peers_dir),
            "--no-arxiv",
            "--out-dir",
            str(out_v1),
        ]
    )
    assert rc1 == 0
    c1 = json.loads((out_v1 / "cohort.json").read_text(encoding="utf-8"))
    assert c1["tier_mode"] == "A"
    assert "local_path" not in json.dumps(c1)

    rc2 = cli_mod.main(
        [
            "fetch-cohort",
            "--candidate",
            str(v2_tex),
            "--venue",
            "STAT-SINICA",
            "--custom-kind",
            "journal",
            "--freeze-from",
            str(out_v1 / "cohort.json"),
            "--out-dir",
            str(out_v2),
        ]
    )
    assert rc2 == 0
    c2 = json.loads((out_v2 / "cohort.json").read_text(encoding="utf-8"))
    assert c1["cohort_sha256"] == c2["cohort_sha256"]
    assert c1["candidate_sha256"] != c2["candidate_sha256"]


def test_jeffreys_interval_bounds_monotone():
    lo0, hi0 = jeffreys_interval(0, 10, 0.90)
    lo5, hi5 = jeffreys_interval(5, 10, 0.90)
    lo10, hi10 = jeffreys_interval(10, 10, 0.90)
    assert lo0 == 0.0 and hi0 < 0.25
    assert 0.25 < lo5 < 0.50 < hi5 < 0.75
    assert lo10 > 0.75 and hi10 == 1.0


def test_peer_tex_download_and_cli_tex_fingerprint(tmp_path: pathlib.Path):
    import gzip
    import io
    from pa_core.fetchers import download_peer_arxiv_tex_sources

    peer_body = (
        "Variance-reduced stochastic optimization accelerates empirical risk minimization under strong convexity across realistic batch regimes. " * 25
    )
    clean_peer_tex = (
        "\\documentclass{article}\n\\begin{document}\n"
        "\\begin{abstract}\nIteration complexity scales linearly with condition number at logarithmic memory cost.\n\\end{abstract}\n"
        f"\\section{{Introduction}}\n{peer_body}\n"
        "\\paragraph{Contributions.}\n\\begin{itemize}\\item Main result.\\end{itemize}\n"
        f"\\section{{Experiments}}\n\\paragraph{{Datasets.}} {peer_body}\n"
        "\\end{document}\n"
    )
    gz_bytes = gzip.compress(clean_peer_tex.encode("utf-8"))

    class _FakeResp:
        def __init__(self, data: bytes) -> None:
            self._buf = io.BytesIO(data)

        def read(self, n: int = -1) -> bytes:
            return self._buf.read(n)

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

    peers = [{"id": f"p{i}", "arxiv_id": f"2501.0000{i}"} for i in range(1, 6)]
    tex_dir = tmp_path / "tex_src"
    saved = download_peer_arxiv_tex_sources(
        peers,
        tex_dir,
        polite_sleep_sec=0.0,
        opener=lambda req, timeout=25: _FakeResp(
            gzip.compress(clean_peer_tex.replace("Main result.", f"Main result for {req.full_url}.").encode("utf-8"))
        ),
    )
    assert len(saved) == 5

    bad_cand = tmp_path / "oversteered.tex"
    bad_cand.write_text(
        "\\documentclass{article}\n\\begin{document}\n"
        "\\begin{abstract}\nThreshold obeys $\\sqrt{2}z_\\alpha/\\rho$ with $\\Theta(\\log k)$ and $\\Omega(k)$ at $\\alpha=0.01$.\n\\end{abstract}\n"
        "\\section{Introduction}\n"
        "\\paragraph{Why reuse?} Question one? (Q1) Why fail? (Q2) Why degrade?\n\n"
        "\\paragraph{Why visibility?} More text.\n\n"
        "\\paragraph{Why tools?} More text.\n\n"
        "\\paragraph{Why restart?} More text.\n"
        "\\end{document}\n",
        encoding="utf-8",
    )
    fp_out = tmp_path / "peer_tex_fingerprint.json"
    cal_out = tmp_path / "tex_calibration.json"
    rc = cli_mod.main(
        [
            "tex-fingerprint",
            "--tex-dir",
            str(tex_dir),
            "--venue",
            "ICML",
            "--candidate",
            str(bad_cand),
            "--out",
            str(fp_out),
            "--calibration-out",
            str(cal_out),
        ]
    )
    assert rc == 0
    assert fp_out.is_file() and cal_out.is_file()
    cal = json.loads(cal_out.read_text(encoding="utf-8"))
    groups = {d["group"] for d in cal["directives"]}
    assert {"abstract_math", "intro_fragmentation", "intro_questions"}.issubset(groups)


def test_false_pass_repairs_routing_split_cvpr_and_coauthor_profile(tmp_path: pathlib.Path):
    from pa_core.routing_and_voice import analyze_topical_routing_channels, build_private_coauthor_style_profile

    # 1. Empty peers must return `unverified` scope fit (NEVER `clear`!), and missing hashes must NOT mark cohort_frozen=True!
    _, vetoes_empty = compute_taste_card_and_vetoes("Draft text.", {"peers": []}, {})
    assert vetoes_empty[0]["status"] == "unverified"
    no_hash_run = {"cohort": {"venue_code": "ICML", "peers": [{"id": "A"}]}, "standing": {"tier_mode": "A"}}
    assert compare_frozen_cohort_runs(no_hash_run, no_hash_run)["cohort_frozen"] is False

    # 2. CVPR built-in venue resolves cleanly
    v_code, v_meta = get_venue("CVPR")
    assert v_code == "CVPR" and v_meta["main_body_page_limit"] == 8

    # 3. 3-Channel routing split: statistical shrinkage abstract paired with 80% graph-hardware bibliography triggers warning!
    routing = analyze_topical_routing_channels(
        title="Minimax James-Stein Shrinkage Calibration for High-Dimensional Regression",
        abstract="We construct minimax risk shrinkage estimators controlling mean-squared prediction error under weak dependence.",
        keywords=["minimax shrinkage estimation", "high-dimensional covariance"],
        cited_titles=[
            "Distributed GPU Kernel Fusion for Large Graph Neural Networks",
            "Hardware-Aware Quantized Tensor Compilers for Edge Accelerators",
            "Low-Bitwidth Systolic Array Scheduling on Custom ASICs",
            "Memory-Bandwidth Partitioning for Sparse Matrix Accelerators",
            "Minimax Shrinkage Estimation Bounds",
        ],
        area_exemplars={
            "statistical_theory": [
                "Minimax James-Stein shrinkage estimators and high-dimensional covariance risk bounds",
                "Finite-sample concentration inequalities and minimax regression risk under weak dependence",
            ],
            "systems_hardware": [
                "Distributed GPU kernel fusion quantized tensor compilers for edge ASICs and accelerators",
                "Low-bitwidth systolic array scheduling and memory-bandwidth partitioning for sparse matrices",
            ],
        },
    )
    assert routing["status"] == "CHANNEL_DISAGREEMENT_WARNING"
    assert routing["channel_leaders"]["title_abstract"] == "statistical_theory"
    assert routing["channel_leaders"]["bibliography"] == "systems_hardware"

    # 4. Private coauthor profile deduplicates identical works and exports ZERO names or verbatim snippets
    body = "Nonparametric regression under weak dependence achieves optimal convergence rates. " * 45
    c_files: list[pathlib.Path] = []
    for i in range(4):
        cp = tmp_path / f"coauthor_{i}.tex"
        cp.write_text(f"\\documentclass{{article}}\\begin{{document}}\\section{{Introduction}}\nPaper {i}. {body}\\end{{document}}", encoding="utf-8")
        c_files.append(cp)
    prof = build_private_coauthor_style_profile(c_files + [c_files[0], c_files[1]])
    assert prof["distinct_manuscripts"] == 4
    assert prof["status"] == "CALIBRATED_WEAK_PRIOR"


def test_round10_fulltext_cohort_hash_and_blind_v0_vs_overhaul_gate(tmp_path: pathlib.Path) -> None:
    from pa_core.fetchers import compute_cohort_sha256
    from pa_core.overhaul_gate import ingest_head_to_head_overhaul_duel, plan_head_to_head_overhaul_duel
    from pa_core.stats import compare_frozen_cohort_runs

    # 1. Changing evaluated full_text beyond char 500 MUST change `cohort_sha256` and trigger `--strict-frozen`!
    shared_prefix = "A" * 600
    p_a = [{"id": "P1", "title": "T", "year": 2025, "abstract": shared_prefix, "full_text": shared_prefix + " body v1"}]
    p_b = [{"id": "P1", "title": "T", "year": 2025, "abstract": shared_prefix, "full_text": shared_prefix + " body v2"}]
    sha_a = compute_cohort_sha256(p_a)
    sha_b = compute_cohort_sha256(p_b)
    assert sha_a != sha_b

    run1 = {"cohort": {"venue_code": "ICML", "peers": p_a, "cohort_sha256": sha_a}, "standing": {"tier_mode": "A"}}
    run2 = {"cohort": {"venue_code": "ICML", "peers": p_b, "cohort_sha256": sha_b}, "standing": {"tier_mode": "A"}}
    with pytest.raises(ValueError, match="Strict frozen-cohort"):
        compare_frozen_cohort_runs(run1, run2, strict_frozen=True)

    # 2. Blind order-swapped `v0` vs `Overhaul` duel gate catches AI slop rewrites AND order-flip position bias!
    v0_p = tmp_path / "v0.tex"
    slop_p = tmp_path / "slop.tex"
    good_p = tmp_path / "good.tex"
    v0_p.write_text("\\title{A Study of Shrinkage}\n\\begin{abstract}We reach 92.4% coverage accuracy.\\end{abstract}\nBody.", encoding="utf-8")
    slop_p.write_text("\\title{Unleashing Holistic Shrinkage}\n\\begin{abstract}A seamless novel framework.\\end{abstract}\nBody.", encoding="utf-8")
    good_p.write_text("\\title{Cross-Validated James-Stein Shrinkage: Minimax Risk}\n\\begin{abstract}Cross-validated shrinkage reaches 95.8% coverage with 4.2x lower risk.\\end{abstract}\nBody.", encoding="utf-8")

    slop_plan = plan_head_to_head_overhaul_duel(v0_p, slop_p, venue="ICML", work_dir=tmp_path / "gate_slop", seed=42)
    assert slop_plan["anti_slop_specificity_pass"] is False

    good_dir = tmp_path / "gate_good"
    good_plan = plan_head_to_head_overhaul_duel(v0_p, good_p, venue="ICML", work_dir=good_dir, seed=42)
    assert good_plan["anti_slop_specificity_pass"] is True
    # Verify public tasks JSON contains zero unblinded `CANDIDATE` / `V0` role hints
    pub_txt = pathlib.Path(good_plan["tasks_file"]).read_text(encoding="utf-8")
    assert "CANDIDATE" not in pub_txt and "V0" not in pub_txt

    sealed = json.loads((good_dir / ".sealed_overhaul_manifest.json").read_text(encoding="utf-8"))
    cand_slot = next(s for s, r in sealed["slot_to_role"].items() if r == "CANDIDATE")
    v0_slot = next(s for s, r in sealed["slot_to_role"].items() if r == "V0")

    # Position-bias flip (Draft_Alpha wins when first, Draft_Beta wins when first) -> KEEP_V0!
    rec_flip = ingest_head_to_head_overhaul_duel(
        good_dir,
        {
            "overhaul_duel_forward": {"winner": cand_slot, "clarity_winner": cand_slot},
            "overhaul_duel_reverse": {"winner": v0_slot, "clarity_winner": v0_slot},
        },
        v0_archive_id="snap-v0",
    )
    assert rec_flip["approved_for_phase2_ratchet_rebaseline"] is False and rec_flip["decision"] == "KEEP_V0"

    # Order-consistent win across both presentation orders -> PROMOTE_CANDIDATE!
    rec_win = ingest_head_to_head_overhaul_duel(
        good_dir,
        {
            "overhaul_duel_forward": {"winner": cand_slot, "clarity_winner": cand_slot, "element_winners": {"title": cand_slot, "structure": cand_slot}},
            "overhaul_duel_reverse": {"winner": cand_slot, "clarity_winner": cand_slot, "element_winners": {"title": cand_slot, "structure": cand_slot}},
        },
        v0_archive_id="snap-v0",
    )
    assert rec_win["approved_for_phase2_ratchet_rebaseline"] is True and rec_win["decision"] == "PROMOTE_CANDIDATE"


def test_peer_title_and_figure1_norms_on_taste_card() -> None:
    from pa_core.taste_card import extract_peer_title_and_figure1_norms

    peers = [
        {
            "id": "p1",
            "title": "SVRG-Plus: Variance-Reduced Stochastic Optimization for Convex Losses",
            "abstract": "We study variance-reduced gradient methods under heavy-tailed noise.",
            "full_text": r"\begin{figure*}[t]\includegraphics{fig1.pdf}\caption{Failure contrast and mechanism overview.}\end{figure*}",
        },
        {
            "id": "p2",
            "title": "Adaptive Polyak Step Sizes Under Heavy-Tailed Gradients",
            "abstract": "Adaptive step sizes control excess risk in finite samples.",
            "full_text": r"\begin{figure*}[t]\includegraphics{hero.pdf}\caption{System pipeline and update schematic.}\end{figure*}",
        },
        {
            "id": "p3",
            "title": "Minimax Acceleration for Finite-Sum Empirical Risk",
            "abstract": "Optimal convergence calibration on real-data benchmark datasets.",
            "full_text": r"\begin{figure}[t]\includegraphics{acc.pdf}\caption{Loss curve.}\end{figure}",
        },
        {
            "id": "p4",
            "title": "Momentum Clipping: Stability Bounds and Regimes",
            "abstract": "Gradient clipping stability bounds with open-source code on github.com.",
            "full_text": r"\begin{figure*}[t]\includegraphics{arch.pdf}\caption{Optimization architecture diagram.}\end{figure*}",
        },
    ]
    norms = extract_peer_title_and_figure1_norms(peers)
    assert norms["peer_colon_title_prevalence"] == 0.5
    assert norms["double_col_hero_fig1_prevalence"] == 0.75
    assert norms["mechanism_fig1_prevalence"] == 0.75

    # Draft with 3 curve figures and 0 mechanism figure triggers VETO_ZERO_MECHANISM_FIGURE!
    cand_no_mech = (
        "Variance-reduced stochastic gradient optimization under heavy tails with github.com code and benchmark datasets. " * 25
        + r"\begin{theorem}Bound.\end{theorem}"
        + r"\begin{figure}\caption{Loss 1.}\end{figure}\begin{figure}\caption{Loss 2.}\end{figure}\begin{figure}\caption{Loss 3.}\end{figure}"
    )
    _, v_meta = get_venue("ICML")
    tc, vetoes = compute_taste_card_and_vetoes(cand_no_mech, {"venue_code": "ICML", "venue_name": "ICML", "peers": peers}, v_meta)
    assert tc["peer_title_and_figure1_norms"]["mechanism_fig1_prevalence"] == 0.75
    assert any(v["flag_id"] == "VETO_ZERO_MECHANISM_FIGURE" for v in vetoes)
