# Changelog

## 0.5.1 - 2026-12-19

- **Canonical Public Benchmark Fixtures**:
  - Standardized all unit-test synthetic cohorts onto classic public stochastic optimization and shrinkage estimation benchmarks (SVRG variance reduction, adaptive Polyak step sizes, and James-Stein estimation).

## 0.5.0 - 2026-12-19

- **Empirical Peer Title & Figure-1 Hero/Mechanism Norms on Venue Taste Cards (`pa_core/taste_card.py`)**:
  - Added `extract_peer_title_and_figure1_norms` computing peer title word-count IQR, colon (`Hook: Mechanism`) prevalence, double-column hero Figure-1 (`figure*`) prevalence, and mechanism/failure-contrast Figure-1 prevalence directly inside every Venue Taste Card, plus `VETO_ZERO_MECHANISM_FIGURE` when a multi-figure draft lacks any mechanism diagram.
- **CI-Verified `CAPABILITIES.md` & Reusable `AGENTS.md`**:
  - Added [`CAPABILITIES.md`](CAPABILITIES.md) mechanically verified against live modules and tests in CI, and [`AGENTS.md`](AGENTS.md) for cross-agent positioning loops.

## 0.4.0 - 2026-12-19

- **Order-Swapped Blind `v0` vs. `Overhaul` Head-to-Head Gate (`pa_core/overhaul_gate.py`, `compare-drafts`)**:
  - Added symmetric blinding (`Draft_Alpha` vs `Draft_Beta`) and order-swapped Prosecutor $\rightarrow$ Evidence-Bound Defender $\rightarrow$ Judge task generation + Anti-Slop Specificity Floor verification, emitting machine-signed `foundry.overhaul-gate-receipt/1.0` receipts so major rewrites only replace archived `v0` when demonstrably superior without position bias.
- **Full-Text Frozen-Cohort Hashing (`compute_cohort_sha256`, `compare-runs --strict-frozen`)**:
  - Upgraded `cohort_sha256` to hash full evaluated peer body texts (not merely metadata + 500-char abstract prefixes) and added `--strict-frozen` enforcement in `compare-runs`.

## 0.3.0 - 2026-12-19

- **Offline 3-Channel TPMS/SPECTER Topical Routing & Private Collaborator Voice Profiles (`pa_core/routing_and_voice.py`)**:
  - Added `routing-check` comparing `Title+Abstract`, `Keywords`, and `Bibliography` against $\ge 2$ candidate areas/tracks with Leave-One-Out citation stability (catching bibliography-induced reviewer-pool routing splits without sending unpublished text externally).
  - Added `coauthor-profile` extracting SHA-256-deduplicated, LOO-stable personal `.tex` structural priors with zero author-name or snippet leakage.
- **Cohort Lock & False-Pass Hardening**:
  - Added `CVPR` to built-in `assets/venues.json`.
  - Fixed `VETO_SCOPE_FIT` to report `status: "unverified"` (never `"clear"`) when $<4$ usable peers exist, required non-empty `cohort_sha256` equality in `compare_frozen_cohort_runs`, and synced flattened SHA-256 peer deduplication + two-sided `[floor, ceiling]` envelopes in `tex_fingerprint.py`.

## 0.2.0 - 2026-12-19

- **Empirical Peer `.tex` Source Downloading & 23-Feature Section Fingerprinting (`--fetch-tex` & `tex-fingerprint`)**:
  - Added `download_peer_arxiv_tex_sources` (`pa_core/fetchers.py`) to retrieve and cache matched peers' arXiv `.tex` e-print bundles (`<out-dir>/tex_src/`) with polite rate spacing, HTML/PDF rejection, and zero-network reuse on `--freeze-from` revision runs.
  - Added shared 23-feature section-scoped `.tex` structural extractor (`pa_core/tex_fingerprint.py`, byte-compatible with `ChaoanLi/academic-writing` `v1.1.0`) with small-$K$ order-statistic + Gamma-Poisson outlier detection, Leave-One-Out (LOO) peer self-calibration, anti-displacement scaffolding mass checks, and `peer_anchor_cli.py tex-fingerprint` subcommand.

## 0.1.0 - 2026-12-18

- Initial release of `peer-anchor`: zero-dependency Python 3.10+ CLI and Agent Skill for blind peer-anchored comparative positioning across **Statistics, Applied Mathematics, and UQ journals** (`AOS`, `JASA-TM`, `JASA-ACS`, `BIOMETRIKA`, `JRSSB`, `TECHNOMETRICS`, `SIAM-JUQ`, `BERNOULLI`, `JMLR`), **ML conferences** (`ICLR`, `NEURIPS`, `ICML`, `AISTATS`), and **research grants** (`NSF-DMS-STAT`, `NSF-DMS-CM`, `NSF-CISE-III`, `NIH-R01-BIOSTAT`).
- Implemented privacy-preserving local BM25 + bigram TF-IDF + Maximal Marginal Relevance (MMR) cohort matcher over Crossref, OpenAlex, `arXiv v1` pre-revision lookup, DBLP, NSF Award Search API v1, NIH RePORTER API v2, and local reference directories.
- Implemented deterministic **Venue Taste Cards** and **Editorial / Desk-Reject Veto Screening**.
- Implemented host-independent blind evaluation broker (`Stage A` quote-verified factual skeletons + recognition probe, `Stage B` physically isolated Scientific Value vs. Evidence Credibility rankings with Safe-Toy harmonic guard, `Stage C` bidirectional Prosecutor $\rightarrow$ Evidence-Bound Defender $\rightarrow$ Judge duels).
- Enforced Three-Tier Statistical Reporting Ladder (`Tier A` Anchored Peer Standing with 90% Jeffreys intervals, `Tier C` OpenReview calibrated conference probability with provenance, `Tier D` Descriptive Taste Card fallback), CSP-hardened `dashboard.html`, frozen-cohort `compare-runs` $\Delta$-tracker, and `aw.review/1` bottleneck export for [`ChaoanLi/academic-writing`](https://github.com/ChaoanLi/academic-writing)'s `paper-workbench`.
