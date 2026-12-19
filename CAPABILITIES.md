# CAPABILITIES.md — CI-Verified Capability Registry (`peer-anchor`)

Every row below binds a peer-anchored positioning capability to an executable module, symbol, and automated test verified mechanically by `tests/test_packaging.py::test_capabilities_registry_matches_live_code_and_tests`.

| ID | Capability | Module | Symbol | Test |
|---|---|---|---|---|
| PA-01 | MMR self-match & collaborative-twin deduplicated $K=10$ peer selection | `pa_core.similarity` | `rank_and_select_mmr` | `tests/test_peer_anchor.py::test_mmr_deduplicates_self_match_and_collaborative_nsf_twins` |
| PA-02 | Symmetric identity/preamble/grant-ID blinding (`Item_01..Item_11`) | `pa_core.blinding` | `create_blinded_cohort` | `tests/test_peer_anchor.py::test_blinding_strips_preamble_comments_grant_ids_and_normalizes_modality` |
| PA-03 | Deterministic Venue Taste Card, LOO scope-fit veto, & Title/Figure-1 empirical norms | `pa_core.taste_card` | `extract_peer_title_and_figure1_norms` | `tests/test_peer_anchor.py::test_peer_title_and_figure1_norms_on_taste_card` |
| PA-04 | 23-feature empirical peer `.tex` fingerprinting (LOO-calibrated, SHA-256 deduplicated) | `pa_core.tex_fingerprint` | `build_peer_tex_fingerprint` | `tests/test_peer_anchor.py::test_false_pass_repairs_routing_split_cvpr_and_coauthor_profile` |
| PA-05 | Offline 3-channel TPMS/SPECTER routing check & zero-leakage collaborator style prior | `pa_core.routing_and_voice` | `analyze_topical_routing_channels` | `tests/test_peer_anchor.py::test_false_pass_repairs_routing_split_cvpr_and_coauthor_profile` |
| PA-06 | Full-text SHA-256 frozen-cohort tracking & order-swapped blind `v0` vs `Overhaul` duel gate | `pa_core.overhaul_gate` | `plan_head_to_head_overhaul_duel` | `tests/test_peer_anchor.py::test_round10_fulltext_cohort_hash_and_blind_v0_vs_overhaul_gate` |
| PA-07 | Standalone offline HTML positioning dashboard & `paper-workbench` bottleneck exporter | `pa_core.dashboard` | `export_bottlenecks_to_workbench` | `tests/test_peer_anchor.py::test_peer_title_and_figure1_norms_on_taste_card` |
