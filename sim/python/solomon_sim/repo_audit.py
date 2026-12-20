"""Automated repository integrity audit: links, neutral aerospace style, licenses, and ASCII PS1."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

IGNORE_DIRS = {
    ".git",
    ".venv",
    ".pytest_cache",
    "__pycache__",
    ".ruff_cache",
    ".agents",
    "modernize",
}


@dataclass(frozen=True)
class RepoAuditResult:
    links_checked: int
    broken_links: tuple[str, ...]
    style_issues: tuple[str, ...]
    license_issues: tuple[str, ...]
    ps1_ascii_issues: tuple[str, ...]
    passed: bool


def _iter_repo_files(repo_root: Path, suffix: str) -> list[Path]:
    out: list[Path] = []
    for p in sorted(repo_root.rglob(f"*{suffix}")):
        if any(part in IGNORE_DIRS for part in p.parts):
            continue
        out.append(p)
    return out


def find_repo_root(start: Path | None = None) -> Path:
    """Locate repository root cleanly whether solomon_sim is editable or installed in site-packages."""
    candidates: list[Path] = []
    if start is not None:
        candidates.append(start.resolve())
    cwd = Path.cwd().resolve()
    candidates.extend([cwd, *cwd.parents])
    here = Path(__file__).resolve()
    candidates.extend(here.parents)
    for cand in candidates:
        if (cand / "sim" / "multiphysics").is_dir() and (cand / "cad").is_dir():
            return cand
    return cwd


def run_repo_audit(repo_root: Path | None = None, verbose: bool = True) -> RepoAuditResult:
    """Audit all tracked Markdown and PowerShell files for links, style, BOM, and license parity."""
    root = find_repo_root(repo_root)
    link_re = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")

    links_checked = 0
    broken_links: list[str] = []
    style_issues: list[str] = []
    license_issues: list[str] = []
    ps1_issues: list[str] = []

    for md in _iter_repo_files(root, ".md"):
        rel = str(md.relative_to(root)).replace("\\", "/")
        raw = md.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            style_issues.append(f"{rel}: UTF-8 BOM present")
        text = raw.decode("utf-8-sig")

        # 1. Relative Markdown link verification
        for m in link_re.finditer(text):
            target_raw = m.group(1).strip()
            if target_raw.startswith(("http://", "https://", "mailto:", "#")):
                continue
            links_checked += 1
            target_path = target_raw.split("#")[0]
            if not target_path:
                continue
            resolved = (md.parent / target_path).resolve()
            if not resolved.exists():
                broken_links.append(f"{rel} -> {target_raw}")

        # 2. Strict AGENTS.md section 3 aerospace writing rules
        if "\u2014" in text or "\u2013" in text:
            style_issues.append(f"{rel}: contains em-dash or en-dash")
        for line_no, line in enumerate(text.splitlines(), 1):
            cleaned = re.sub(r"!\[", "", line)
            cleaned = re.sub(r"> \[!(?:NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]", "", cleaned)
            if "!" in cleaned:
                style_issues.append(f"{rel}:L{line_no}: exclamation mark outside image syntax")
            if any(ord(ch) >= 0x2600 for ch in line):
                style_issues.append(f"{rel}:L{line_no}: decorative Unicode/emoji character")
        if md.name != "AGENTS.md" and "file:///" in text:
            style_issues.append(f"{rel}: local file:/// path leaked")

        # 3. Documentation license consistency (must match LICENSE: CC-BY-SA-4.0, never bare CC-BY-4.0)
        if re.search(r"CC-BY-4\.0\b", text):
            license_issues.append(f"{rel}: uses CC-BY-4.0 instead of CC-BY-SA-4.0")

    # 4. Pure 7-bit ASCII check on PowerShell scripts in sim/ and docs/assets/
    for ps1 in _iter_repo_files(root, ".ps1"):
        rel = str(ps1.relative_to(root)).replace("\\", "/")
        if not rel.startswith(("sim/", "docs/assets/")):
            continue
        txt = ps1.read_text(encoding="utf-8")
        if any(ord(ch) > 127 for ch in txt):
            ps1_issues.append(f"{rel}: non-ASCII byte in PowerShell script")

    passed = not (broken_links or style_issues or license_issues or ps1_issues)

    if verbose:
        print("=== REPOSITORY INTEGRITY AUDIT ===")
        print(f"Markdown links checked: {links_checked} (broken: {len(broken_links)})")
        print(
            f"Issues: style={len(style_issues)}, license={len(license_issues)}, "
            f"ps1_ascii={len(ps1_issues)}"
        )
        for msg in broken_links + style_issues + license_issues + ps1_issues:
            print(f"  ISSUE: {msg}")
        print(f">>> REPOSITORY AUDIT STATUS: {'PASSED' if passed else 'FAILED'} <<<")

    return RepoAuditResult(
        links_checked=links_checked,
        broken_links=tuple(broken_links),
        style_issues=tuple(style_issues),
        license_issues=tuple(license_issues),
        ps1_ascii_issues=tuple(ps1_issues),
        passed=passed,
    )


if __name__ == "__main__":
    res = run_repo_audit(verbose=True)
    raise SystemExit(0 if res.passed else 1)
