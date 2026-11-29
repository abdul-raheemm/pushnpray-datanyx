"""Docs must point at things that exist: every repo path in backticks and every relative markdown link."""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent.parent
TOP = ("app/", "cropwise/", "data/", "docs/", "scripts/", "tests/", "research/")
TOP_FILES = {"README.md", "AGENTS.md", "CLAUDE.md", "requirements.txt", "pyproject.toml", ".env.example"}
SKIP_DIRS = ("research/teammates/", "research/plans/")    # earlier teammate notes, kept as written


def docs():
    files = subprocess.run(["git", "ls-files", "*.md"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    return [ROOT / f for f in files if not f.startswith(SKIP_DIRS)]


def candidates(text):
    for span in re.findall(r"`([^`\n]+)`", text):
        p = span.strip().split()[0].rstrip(".,;:)")
        p = re.sub(r"(:\d+)$|§.*$", "", p)
        if any(ch in p for ch in "<>*{}…|") or p.startswith(("http", "-", "/")):
            continue
        if p.startswith(TOP) or p in TOP_FILES:
            yield p


def test_backticked_repo_paths_exist():
    missing = [f"{d.relative_to(ROOT)}: {p}" for d in docs() for p in candidates(d.read_text(encoding="utf-8"))
               if not (ROOT / p).exists() and not (ROOT / p.rstrip("/")).exists()]
    assert not missing, "\n".join(missing)


def test_relative_markdown_links_resolve():
    bad = []
    for d in docs():
        for target in re.findall(r"\]\(([^)\s]+)\)", d.read_text(encoding="utf-8")):
            if target.startswith(("http", "#", "mailto:")):
                continue
            path = target.split("#")[0].split(":")[0]
            if path and not (d.parent / path).exists():
                bad.append(f"{d.relative_to(ROOT)} -> {target}")
    assert not bad, "\n".join(bad)
