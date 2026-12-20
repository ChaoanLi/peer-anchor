> [!IMPORTANT]
> **Unified into [`ChaoanLi/PaperArsenal`](https://github.com/ChaoanLi/PaperArsenal)** — `peer-anchor`, the 4-skill `academic-writing` suite, and the autonomous research engine (`arsenal top` SSH TUI, `arsenal serve`, and Socratic onboarding) are now actively maintained in a single flagship repository: **[github.com/ChaoanLi/PaperArsenal](https://github.com/ChaoanLi/PaperArsenal)** · **[Interactive Showcase](https://chaoanli.github.io/PaperArsenal/)**.

<div align="center">

<img src="assets/banner.svg" alt="peer-anchor: blind peer-anchored comparative positioning, Venue Taste Cards, and bottleneck diagnostics for journals, conferences, and research grants" width="880">

<br>

[![CI](https://github.com/ChaoanLi/peer-anchor/actions/workflows/ci.yml/badge.svg)](https://github.com/ChaoanLi/peer-anchor/actions/workflows/ci.yml)
&nbsp;[![version](https://img.shields.io/badge/version-0.5.0-2e3a8c?style=flat-square)](CHANGELOG.md)
&nbsp;[![venues](https://img.shields.io/badge/targets-Journals_%C2%B7_Conferences_%C2%B7_Grants-2e3a8c?style=flat-square)](#built-in-journals-conferences-and-funding-programs)
&nbsp;[![license](https://img.shields.io/badge/license-MIT-2e3a8c?style=flat-square)](LICENSE)
&nbsp;![python](https://img.shields.io/badge/python-3.10%2B_%C2%B7_stdlib_only-334155?style=flat-square)

**English** · **[简体中文](README.zh-CN.md)** · **[CI-Verified Capabilities](CAPABILITIES.md)** · **[Agent Protocol (`AGENTS.md`)](AGENTS.md)** · **[Interactive Dashboard Demo](docs/demo/dashboard.html)** · **[Statistical Methodology](METHODOLOGY.md)**

</div>

**An AI reviewer scores your draft `7.5 / 10`. How would it score the papers or awards your target venue actually accepted?**

`peer-anchor` benchmarks your manuscript or grant proposal against **$K=10$ real, recently published papers or funded awards** from your target **statistics/math/UQ journal**, **ML conference**, or **NSF/NIH program**—using local privacy-preserving matching, deterministic **Venue Taste Cards**, strict **blind comparative ranking** (separating *Scientific Value* from *Evidence Credibility*), and **bidirectional Prosecutor $\rightarrow$ Evidence-Bound Defender $\rightarrow$ Judge duels**.

```bash
npx skills add ChaoanLi/peer-anchor -g
```

[How It Works](#how-it-works) · [Honest 3-Tier Statistical Ladder](#honest-three-tier-statistical-reporting-ladder) · [Supported Venues & Grants](#built-in-journals-conferences-and-funding-programs) · [Quick Start](#quick-start) · [Companion Workbench (`academic-writing`)](#companion-revision-suite-academic-writing)

---

## Why we built `peer-anchor`

Generalizing [`mikutyan4/P-Accept`](https://github.com/mikutyan4/P-Accept)'s blind peer-anchoring breakthrough beyond AI conferences to **academic journals** (*AoS*, *JASA*, *Biometrika*, *Technometrics*, *SIAM/ASA JUQ*, *JMLR*) and **research grants** (*NSF DMS/CISE*, *NIH R01*) requires solving three hard problems:

1. **Statistical Non-Identifiability of Journal/Grant Probabilities**: OpenReview AI conferences publish rejected papers ($Y=0$), allowing a binary probability calibrator to be fitted and tested. Journals and funding agencies never publish rejected submissions ($f_0$ is unobserved), and decisions follow multi-stage funnels (*Editor/AE Desk-Reject $\rightarrow$ Multi-Round R&R $\rightarrow$ Acceptance*, or *Panel Triage $\rightarrow$ Program Portfolio*). Slapping a fake `78.4%` acceptance probability onto an *Annals of Statistics* draft or *NSF DMS* proposal is statistical pseudo-science.
2. **Venue Taste & Desk-Reject Vetoes**: A mathematically deep paper with zero real-data application can thrive at *AoS* or *Bernoulli* while facing immediate AE desk-rejection at *JASA* or *Technometrics*. A polished, bug-free incremental tweak (**Safe Toy**) can fool naive LLM reviewers unless **Scientific Value ($V$)** and **Evidence Credibility ($H$)** are physically separated.
3. **Comparing Unrevised Drafts & Actual `.tex` Structural Norms Against Real Peers**: Published journal articles have survived 1–3 rounds of referee polishing, and generic LLM writing guides often over-steer drafts into unnatural formatting (stuffing `$...$` symbols into OpenReview abstracts or chopping ML/stats Introductions into 7 `\paragraph{Why...}` blocks). Whenever an accepted peer resolves to arXiv, `peer-anchor` locates its `arXiv v1` initial submission, optionally downloads its **arXiv `.tex` LaTeX e-print source** (`--fetch-tex` / `tex-fingerprint`), extracts a **23-feature section-scoped `.tex` structural fingerprint** (`peer_tex_fingerprint.json`), and locks the cohort across revisions (`compare-runs`).

---

## How it works

<div align="center">
<img src="assets/workflow.svg" alt="Five-stage workflow: Retrieve Matched Cohort, Deterministic Taste Card & Vetoes, Blind V×H Ranking, Bidirectional Duels, and Frozen-Cohort Workbench Loop" width="880">
</div>

1. **Privacy-Preserving Cohort Retrieval (0 Paid API Keys)**: Fetches venue-level metadata via **Crossref**, **DBLP**, **NSF Award Search API v1**, **NIH RePORTER API v2**, and optional **OpenAlex**, then ranks similarity **100% locally** on your machine via BM25 + bigram TF-IDF + Maximal Marginal Relevance (MMR). Your unpublished draft text is **never** sent to external search engines.
2. **Deterministic Venue Taste Card & Veto Check**: Before any LLM evaluation runs, measures cohort norms (real-data prevalence, formal theory prevalence, reproducibility statements, scope cohesion percentile, page budget, NSF Broader Impacts) and flags structural desk-reject risks.
3. **Zero-Leakage Shuffled Blinding (`Doc_01 .. Doc_11`)**: Strips author blocks, affiliations, acknowledgments, grant IDs, GitHub URLs, and venue headers; equalizes text budgets; and seals identity mappings inside `.sealed_manifest.json` (never exposed to evaluator subagents).
4. **Host-Driven Isolated Evaluation (`Stage A -> Stage B -> Stage C`)**:
   - *Stage A*: Scoreless factual skeleton extraction with machine-verified verbatim quotes ($\le 25$ words) and a pretraining recognition probe.
   - *Stage B*: Physically isolated **Scientific Value ($V$)** and **Evidence Credibility ($H$)** ordinal rankings across $M=3$ random permutations + supermodular **Safe-Toy harmonic guard**.
   - *Stage C*: Bidirectional `(Candidate, Peer)` and `(Peer, Candidate)` **Prosecutor $\rightarrow$ Evidence-Bound Defender $\rightarrow$ Judge** duels against stratified anchors (order-flip disagreements cancel identically to a `TIE`).
5. **Interactive Dashboard & `paper-workbench` Export**: Outputs [`docs/demo/dashboard.html`](docs/demo/dashboard.html), `report.md`, `positioning.json`, and `bottlenecks.review.json` (`aw.review/1`) so you can fix top bottlenecks directly inside [`ChaoanLi/academic-writing`](https://github.com/ChaoanLi/academic-writing)'s HTML workbench and re-test on the frozen cohort!

---

## Honest three-tier statistical reporting ladder

| Tier | When Active | What `peer-anchor` Reports (See [`METHODOLOGY.md`](METHODOLOGY.md)) |
| :--- | :--- | :--- |
| **Tier A: Anchored Peer Standing** *(Default for Journals & Grants)* | Target has verified published/funded peers ($K \ge 6$), no public reject corpus | **Empirical Peer Win-Share** ($\hat{q}_V, \hat{q}_H \in [0, 1]$), **90% Jeffreys $\mathrm{Beta}(w+\tfrac{1}{2}, K-w+\tfrac{1}{2})$ interval**, permutation spread, order-swap consistency, **Safe-Toy alert**, and deterministic **Desk-Reject Veto flags**. **No fabricated probability.** |
| **Tier C: Externally Calibrated** | OpenReview ML conference with validated reject+accept Borda benchmark (`ICLR`) | Everything in Tier A **plus** prior-adjusted symmetric-Borda calibrated $P(\text{Accept})$ printed alongside its exact validation $N$, ROC-AUC, and ECE provenance (`NEURIPS`, `ICML`, and `AISTATS` default to Tier A unless a venue-specific calibrator is supplied). |
| **Tier D: Descriptive Only** | Fewer than $6$ verified peers accessible (never padded with random preprints) | Deterministic **Venue Taste Card** and editorial veto checklist only; abstains from peer percentile claims. |

---

## Built-in journals, conferences, and funding programs

Run `python skills/peer-anchor/scripts/peer_anchor_cli.py venues` to inspect all built-in targets (or supply `--local-dir` for any custom paywalled venue):

- **Statistics, OR/Management Science & UQ Journals (Tier A)**: `AOS` (*Annals of Statistics*), `JASA-TM` (*JASA Theory & Methods*), `JASA-ACS` (*JASA Applications & Case Studies*), `BIOMETRIKA` (*Biometrika*), `JRSSB` (*JRSS Series B*), `TECHNOMETRICS` (*Technometrics*), `AOAS` (*Annals of Applied Statistics*), `JBES` (*Journal of Business & Economic Statistics*), `MANAGEMENT-SCIENCE` (*Management Science*, alias `MS`), `OPERATIONS-RESEARCH` (*Operations Research*, alias `OR`), `MSOM` (*M&SOM*), `SIAM-JUQ` (*SIAM/ASA Journal on Uncertainty Quantification*), `BERNOULLI` (*Bernoulli*), `JMLR` (*Journal of Machine Learning Research*) — plus automatic Crossref ISSN resolution for any other journal title.
- **Machine Learning & Computer Vision Conferences (Tier C / Tier A)**: `ICLR`, `NEURIPS`, `ICML`, `AISTATS`, `CVPR`.
- **Federal Research Grants (Tier A)**: `NSF-DMS-STAT` (*NSF DMS Statistics*), `NSF-DMS-CM` (*NSF DMS Computational Mathematics*), `NSF-CISE-III` (*NSF CISE Foundational ML/Data*), `NIH-R01-BIOSTAT` (*NIH R01 Biostatistics & Quantitative Methods* — compares Project Summary / Specific Aims against recent funded awards, deduplicating collaborative twins and continuation years).

---

## Quick start

### Install as an Agent Skill (Claude Code, Codex, Antigravity, Cursor)
```bash
npx skills add ChaoanLi/peer-anchor -g
```
Or via Claude Code Plugin Marketplace:
```text
/plugin marketplace add ChaoanLi/peer-anchor
/plugin install peer-anchor@peer-anchor
```

### Prompt your AI coding agent
```text
Use peer-anchor to benchmark main.tex against JASA-TM (2024-2026, K=10).
Build the Venue Taste Card, run blind Stage A/B/C comparisons via isolated subagents,
open dashboard.html, and tell me the top 2 revisions that would flip lost peer duels.
```

### CLI workflow
```bash
# 1. Fetch K=10 matched peers locally & compute deterministic Venue Taste Card
python skills/peer-anchor/scripts/peer_anchor_cli.py fetch-cohort \
  --candidate main.tex --venue JASA-TM --k 10 --out-dir reviews/jasa_v1

# 2. Generate Taste-Card-only instant screening report (0 LLM tokens!)
python skills/peer-anchor/scripts/peer_anchor_cli.py ingest --work-dir reviews/jasa_v1 --taste-card-only

# 3. Or plan & ingest full blind Stage A -> B -> C comparative evaluation
python skills/peer-anchor/scripts/peer_anchor_cli.py plan --work-dir reviews/jasa_v1 --stage A
# (isolated subagents write responses_stageA.json)
python skills/peer-anchor/scripts/peer_anchor_cli.py plan --work-dir reviews/jasa_v1 --stage B --permutations 3
# (isolated subagents write responses_stageB.json)
python skills/peer-anchor/scripts/peer_anchor_cli.py plan --work-dir reviews/jasa_v1 --stage C
# (isolated subagents write responses_stageC.json)
python skills/peer-anchor/scripts/peer_anchor_cli.py ingest --work-dir reviews/jasa_v1

# 4. Freeze the v1 cohort for revised v2 (zero network calls) & compute paired delta
python skills/peer-anchor/scripts/peer_anchor_cli.py fetch-cohort \
  --candidate main_v2.tex --venue JASA-TM --freeze-from reviews/jasa_v1/cohort.json --out-dir reviews/jasa_v2
# (run Stage A/B/C + ingest on reviews/jasa_v2)
python skills/peer-anchor/scripts/peer_anchor_cli.py compare-runs \
  reviews/jasa_v1/positioning.json reviews/jasa_v2/positioning.json --strict-frozen

# 4b. Order-swapped blind head-to-head `v0` vs. `Overhaul` gate (emits overhaul_gate_receipt.json)
python skills/peer-anchor/scripts/peer_anchor_cli.py compare-drafts \
  --work-dir reviews/overhaul_gate --v0 archived_v0.tex --candidate main_overhaul.tex --venue JASA-TM

# 5. Offline 3-channel TPMS/SPECTER topical routing check & private collaborator .tex voice profile
python skills/peer-anchor/scripts/peer_anchor_cli.py routing-check \
  reviews/routing_spec.json --out reviews/routing_report.json
python skills/peer-anchor/scripts/peer_anchor_cli.py coauthor-profile \
  --tex-dir local_coauthor_papers/ --out reviews/coauthor_voice.json
```

---

## Companion revision suite: `academic-writing`

`peer-anchor` diagnoses **where your work stands and which scientific bottlenecks limit its competitiveness**; it never silently rewrites your manuscript. Pair it with:

- **[`ChaoanLi/academic-writing`](https://github.com/ChaoanLi/academic-writing)** — Consumes `bottlenecks.review.json` (`aw.review/1`) directly in its **Interactive HTML Categorized Diff & R&R Workbench (`paper-workbench`)**, verifies numerical CSV provenance (`paper-rigor`), polishes mathematical exposition & figures (`academic-writing`), and prepares JASA ACS / NeurIPS reproducible or double-blind code supplements (`code-release`).

## Acknowledgments & license

- Blind peer-anchored comparative ranking, Value-vs-Credibility separation, and OpenReview Borda calibration build on ideas and open-source methodology from **[`mikutyan4/P-Accept`](https://github.com/mikutyan4/P-Accept)** (MIT License).
- Bibliographic and award metadata retrieved respectfully via public APIs from **Crossref**, **arXiv**, **DBLP**, **OpenAlex**, **NSF Award Search**, and **NIH RePORTER**.

Released under the [MIT License](LICENSE). Cite via [`CITATION.cff`](CITATION.cff).
