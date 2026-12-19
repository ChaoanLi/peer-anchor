# Statistical Methodology and Identifiability Limits of `peer-anchor`

`peer-anchor` is designed for researchers in statistics, applied mathematics, uncertainty quantification, and machine learning. Consequently, every metric it reports obeys explicit estimands and finite-sample uncertainty bounds rather than heuristic black-box percentages.

---

## 1. Why Naive Probability Transfer Fails for Journals and Grants

Let $Y \in \{0, 1\}$ denote acceptance/funding at target venue $v$ with marginal historical base rate $\pi_v = \Pr_v(Y = 1)$, and let $S(x; R_v)$ denote a blind comparative statistic comparing candidate $x$ against a matched cohort $R_v = (r_1, \ldots, r_K)$ drawn from verified positives $\{Y = 1\}$ at venue $v$. By Bayes' rule,
$$\Pr_v(Y = 1 \mid S = s) = \frac{\pi_v f_{1,v}(s)}{\pi_v f_{1,v}(s) + (1 - \pi_v) f_{0,v}(s)} = \sigma\!\left(\operatorname{logit}\pi_v + \log\frac{f_{1,v}(s)}{f_{0,v}(s)}\right).$$

- **OpenReview Conferences (Tier C)**: Both accepted ($Y=1$) and rejected ($Y=0$) manuscripts are publicly observable, allowing empirical estimation and out-of-fold validation (ROC-AUC, Brier score, ECE) of the log-likelihood ratio $\ell(s) = \log(f_1(s)/f_0(s))$ (see [`mikutyan4/P-Accept`](https://github.com/mikutyan4/P-Accept)).
- **Journals and Grant Programs (Tier A)**: Rejected manuscripts and unfunded proposals are unobserved ($N_0 = 0$). Two venues sharing identical accepted-paper cohorts $f_{1,v}(s)$ and identical base rates $\pi_v$ can have arbitrarily different true acceptance posteriors if their submission pools $f_{0,v}(s)$ differ (desk-reject screening, multi-round R&R filtering, or grant panel triage).

Therefore, `peer-anchor` enforces a strict **Three-Tier Reporting Ladder**:
1. **Tier A (`Anchored Peer Standing`)**: Reports empirical peer win-share $\hat{q}_V, \hat{q}_H \in [0, 1]$ against $K$ matched published/funded peers with finite-sample intervals and deterministic veto checks, setting `calibrated_conference_probability: null`.
2. **Tier C (`Externally Calibrated Conference`)**: Reports anchored peer standing alongside prior-adjusted Borda $P(\text{Accept})$ with its held-out validation $N$, ROC-AUC, and ECE printed beside it.
3. **Tier D (`Descriptive Taste Card Only`)**: Triggered automatically whenever $K < 6$ verified peers are accessible, preventing small-sample rank fabrication.

---

## 2. Scale-Invariant Blind Ranking & Safe-Toy Harmonic Guard (Stage B)

Across $M$ independent random cohort permutations of $\{x\} \cup R_v$, physically isolated prompts produce complete ordinal rankings $\mathrm{rank}_{d,m}(x) \in \{1, \ldots, K+1\}$ separately on **Scientific Value ($d = V$)** and **Evidence Credibility ($d = H$)**. The empirical Borda win-share on aspect $d$ is
$$\hat{q}_d(x; R_v) = \frac{1}{M} \sum_{m=1}^M \left(1 - \frac{\mathrm{rank}_{d,m}(x) - 1}{K}\right) \in [0, 1],$$
which is strictly invariant to any monotone distortion of latent reviewer harshness scales.

To prevent polished, routine extensions ("Safe Toys": high execution credibility $\hat{q}_H$ paired with low scientific novelty $\hat{q}_V$) from outranking genuinely original contributions, composite standing combines the supermodular harmonic mean with linear marginals:
$$\hat{q}_{\mathrm{comp}} = \frac{1}{2}\cdot\frac{2 \hat{q}_V \hat{q}_H}{\hat{q}_V + \hat{q}_H} + \frac{1}{4}\hat{q}_V + \frac{1}{4}\hat{q}_H,$$
and raises an explicit **`safe_toy_warning`** whenever $\hat{q}_H \ge 0.60$ and $\hat{q}_V < 0.32$.

For equivalent peer wins $w = K \hat{q} \in [0, K]$, `peer-anchor` reports the two-sided $90\%$ **Jeffreys interval** from the $\mathrm{Beta}(w + \tfrac{1}{2}, K - w + \tfrac{1}{2})$ quantiles alongside observed permutation spread across the $M$ orderings.

---

## 3. Bidirectional Antisymmetrized Arbitration (Stage C)

For each stratified anchor peer $r_j$, adversarial **Prosecutor $\rightarrow$ Evidence-Bound Defender $\rightarrow$ Judge** duels are run in both $(x, r_j)$ and $(r_j, x)$ presentation orders, emitting binary candidate-win indicators $Y_j^{\mathrm{fwd}}, Y_j^{\mathrm{rev}} \in \{-1, +1\}$. Antisymmetrization
$$h_j = \frac{Y_j^{\mathrm{fwd}} + Y_j^{\mathrm{rev}}}{2} \in \{-1, 0, +1\}, \qquad U_j = \frac{1 + h_j}{2} \in \{0, \tfrac{1}{2}, 1\}$$
cancels additive slot-position bias identically and converts any order-flip disagreement into a transparent `TIE` ($U_j = \tfrac{1}{2}$).

---

## 4. Pre-Revision `arXiv v1` Fairness & Frozen-Cohort $\Delta$-Evaluation

Published journal articles have undergone 1–3 rounds of referee revision, whereas a candidate draft has not. Whenever an accepted peer resolves to arXiv, `peer-anchor` records its **`v1` initial submission URL** (`https://arxiv.org/pdf/<id>v1.pdf`) so authors can benchmark against pre-revision peer versions. During iterative revision, `compare-runs` locks `cohort.json` so rank and credibility changes ($\Delta \hat{q}_V, \Delta \hat{q}_H$) reflect manuscript improvements rather than shifting comparison peers.
