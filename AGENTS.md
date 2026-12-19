# AGENTS.md — Blind Peer-Anchored Positioning & Overhaul Duel Protocol (`peer-anchor`)

When positioning or benchmarking a manuscript or grant proposal against a target journal, ML conference, or funding program:

1. **Fetch & Freeze Real Target-Venue Peers Before Evaluating**:
   - Build a $K=10$ matched recent cohort (`prepare --fetch-tex`) and compute the deterministic **Venue Taste Card** (scope alignment, abstract length IQR, real-data/theory prevalence, title word/colon norms, and Figure-1 hero/mechanism norms) strictly **before** running any LLM comparative ranking.
   - Reuse `--freeze-from` (`--strict-frozen`) on subsequent revision iterations so longitudinal standing deltas are never gamed by swapping peers.
2. **Strict Blind Value ($V$) vs. Credibility ($H$) Isolation**:
   - Evaluate blinded items (`Item_01..Item_11`) with stripped author/institution/venue markers. Never collapse scientific significance ($V$) and evidence credibility ($H$) into a single uncalibrated `7.5/10` scalar.
3. **Order-Swapped `v0` vs. `Overhaul` Head-to-Head Gate (`compare-drafts`)**:
   - Require major structural rewrites to defeat the archived `v0` baseline across both forward and reverse presentation orders (`Draft_Alpha` vs `Draft_Beta`) and clear the Anti-Slop Specificity Floor before rebaselining ratchet epochs.
4. **3-Channel Routing & Zero-Leakage Collaborator Priors**:
   - Run `routing-check` across `Title+Abstract`, `Keywords`, and `Bibliography` to prevent reviewer-pool mismatches, and export bottlenecks directly to `academic-writing`'s `paper-workbench` (`aw.review/1` / `aw.review/2`).
