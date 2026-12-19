"""Packaging, manifest version parity, relative links, and schema contract tests for peer-anchor."""
from __future__ import annotations

import json
import pathlib
import re
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILL_DIR = REPO_ROOT / "skills" / "peer-anchor"
SCRIPTS_DIR = SKILL_DIR / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from pa_core import __version__


def test_skill_frontmatter_and_no_personal_paths():
    skill_md = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    assert skill_md.startswith("---\n")
    end_fm = skill_md.find("\n---\n", 4)
    assert end_fm > 0
    fm = skill_md[4:end_fm]
    assert "name: peer-anchor" in fm
    assert "description:" in fm
    assert len(fm) <= 1200

    for md_file in REPO_ROOT.rglob("*.md"):
        content = md_file.read_text(encoding="utf-8")
        assert not re.search(
            r"[A-Za-z]:[\\/]Users[\\/](?!\.\.\.|<|alice\b|Alice\b|user\b)[A-Za-z0-9._-]+"
            r"|/Users/(?!\.\.\.|<|alice\b|Alice\b|user\b)[A-Za-z0-9._-]+/",
            content,
        )


def test_version_parity_and_valid_manifests():
    ver = __version__
    for rel in ("plugin.json", ".codex-plugin/plugin.json", ".claude-plugin/plugin.json"):
        data = json.loads((REPO_ROOT / rel).read_text(encoding="utf-8"))
        assert data["version"] == ver

    mkt = json.loads((REPO_ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    assert mkt["plugins"][0]["version"] == ver
    assert f'version = "{ver}"' in (REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert f'version: "{ver}"' in (REPO_ROOT / "CITATION.cff").read_text(encoding="utf-8")


def test_markdown_links_and_svg_assets_exist():
    link_re = re.compile(r"\[[^\]]+\]\((?!https?://|mailto:|#)([^)]+)\)")
    img_re = re.compile(r'src="([^"]+)"')
    md_files = [
        REPO_ROOT / "README.md",
        REPO_ROOT / "README.zh-CN.md",
        REPO_ROOT / "AGENTS.md",
        REPO_ROOT / "CAPABILITIES.md",
        REPO_ROOT / "METHODOLOGY.md",
        REPO_ROOT / "CHANGELOG.md",
        SKILL_DIR / "SKILL.md",
        SKILL_DIR / "references" / "venue-taste-guide.md",
    ]
    for mf in md_files:
        assert mf.is_file(), f"Missing {mf}"
        txt = mf.read_text(encoding="utf-8")
        for m in link_re.finditer(txt):
            rel = m.group(1).split("#")[0].strip()
            if rel:
                assert (mf.parent / rel).resolve().exists(), f"Broken link {rel!r} in {mf}"
        for mi in img_re.finditer(txt):
            rel_i = mi.group(1).strip()
            if not rel_i.startswith(("http://", "https://")):
                assert (mf.parent / rel_i).resolve().exists(), f"Broken img {rel_i!r} in {mf}"


def test_capabilities_registry_matches_live_code_and_tests():
    import importlib
    import importlib.util

    cap_path = REPO_ROOT / "CAPABILITIES.md"
    assert cap_path.is_file()
    rows = [ln for ln in cap_path.read_text(encoding="utf-8").splitlines() if ln.strip().startswith("| PA-")]
    assert len(rows) >= 7
    for row in rows:
        cols = [c.strip().strip("`") for c in row.strip().strip("|").split("|")]
        assert len(cols) == 5, f"Malformed row: {row}"
        _pid, _desc, mod_name, sym_name, test_ref = cols
        mod = importlib.import_module(mod_name)
        assert hasattr(mod, sym_name), f"Missing symbol {mod_name}.{sym_name}"
        t_rel, t_fn = test_ref.split("::")
        t_path = (REPO_ROOT / t_rel).resolve()
        assert t_path.is_file(), f"Missing test file {t_rel}"
        t_spec = importlib.util.spec_from_file_location(f"_pa_cap_{_pid.replace('-', '_')}", str(t_path))
        assert t_spec is not None and t_spec.loader is not None
        t_mod = importlib.util.module_from_spec(t_spec)
        sys.modules[t_spec.name] = t_mod
        t_spec.loader.exec_module(t_mod)
        assert hasattr(t_mod, t_fn), f"Missing test {test_ref}"
