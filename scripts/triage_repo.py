"""Deterministic 0-token Phase 1 & Phase 5 repository architecture triage CLI.

Pure read-only standard-library inspector for software-architecture-audit.
Measures production module line ceilings, safety boundaries, error-signature
hotspots, explicit MAX_* bounds, CI workflow presence, and Zero-PII hygiene.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

SKIP_DIRS = {
    ".git",
    ".worktrees",
    ".venv",
    "venv",
    "target",
    "node_modules",
    "dist",
    "build",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".next",
    ".nuxt",
    "vendor",
}

SOURCE_EXTS = {
    ".rs",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".mjs",
    ".cjs",
    ".py",
    ".go",
    ".c",
    ".cc",
    ".cpp",
    ".h",
    ".hpp",
    ".cs",
    ".java",
    ".kt",
    ".swift",
}

TEXT_SCAN_EXTS = SOURCE_EXTS | {
    ".md",
    ".toml",
    ".yml",
    ".yaml",
    ".json",
    ".cfg",
    ".ini",
    ".txt",
}

NON_LOGIC_FILE_NAMES = {
    "i18n_catalog.rs",
    "unit_tests.rs",
    "contract_tests.rs",
    "registry_isolation.rs",
    "test_child.rs",
    "tests.rs",
    "metric_tests.rs",
    "draw_tests.rs",
    "frame_tests.rs",
    "paint_tests.rs",
    "test_surface.rs",
}

SAFE_GENERIC_USERS = (
    "Public|Default|runneradmin|Administrator|alice|bob|demo|example|user|username|dev|runner|foo|bar|baz|test"
)

PII_PATH_RE = re.compile(
    rf"(?:[A-Za-z]:\\Users\\|/Users/|/home/)(?!{SAFE_GENERIC_USERS}\b)[A-Za-z0-9._-]+",
    re.IGNORECASE,
)

UNSAFE_RE = re.compile(r"\bunsafe\s*\{|\bunsafe\s+fn\b")
SAFETY_COMMENT_RE = re.compile(r"//\s*SAFETY:")
RESULT_STRING_RE = re.compile(r"Result<[^,>]+,\s*String>")
LET_DISCARD_RE = re.compile(r"\blet\s+_\s*=")
MAX_CONST_RE = re.compile(r"\b(?:const|final|let|static)\s+MAX_[A-Z0-9_]+\b|\bMAX_[A-Z0-9_]+\s*=")


def is_skipped_path(rel_parts: tuple[str, ...]) -> bool:
    return any(part in SKIP_DIRS for part in rel_parts)


def is_test_or_catalog_file(rel: pathlib.Path) -> bool:
    name = rel.name.lower()
    if name in NON_LOGIC_FILE_NAMES:
        return True
    parts_lower = {p.lower() for p in rel.parts[:-1]}
    if parts_lower & {"tests", "test", "__tests__", "fixtures", "benches", "examples"}:
        return True
    if (
        name.endswith("_test.go")
        or name.endswith("_tests.rs")
        or name.endswith("_test.rs")
        or name.endswith(".test.ts")
        or name.endswith(".spec.ts")
        or name.endswith(".test.tsx")
        or name.endswith(".spec.tsx")
        or name.endswith(".test.js")
        or name.endswith(".spec.js")
        or name.startswith("test_")
    ):
        return True
    return False


def triage_repository(root: pathlib.Path, line_limit: int) -> dict[str, object]:
    files_scanned = 0
    total_loc = 0
    rust_files = 0
    rust_loc = 0
    pure_safe_rust_unforbid: list[str] = []
    forbid_unsafe_files: list[str] = []
    deny_undoc_unsafe_files: list[str] = []
    oversized_files: list[dict[str, object]] = []
    file_metrics: list[dict[str, object]] = []
    pii_hits: list[dict[str, object]] = []

    total_unsafe = 0
    total_safety_comments = 0
    total_result_string = 0
    total_let_discard = 0
    total_max_consts = 0

    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if is_skipped_path(rel.parts):
            continue

        suffix = path.suffix.lower()
        if suffix not in TEXT_SCAN_EXTS:
            continue

        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue

        rel_posix = rel.as_posix()

        for match in PII_PATH_RE.finditer(text):
            line_no = text.count("\n", 0, match.start()) + 1
            pii_hits.append({"file": rel_posix, "line": line_no, "match": match.group(0)})

        if suffix not in SOURCE_EXTS:
            continue

        files_scanned += 1
        lines = len(text.splitlines())
        total_loc += lines
        is_non_logic = is_test_or_catalog_file(rel)

        unsafe_cnt = len(UNSAFE_RE.findall(text)) if suffix == ".rs" else 0
        safety_cnt = len(SAFETY_COMMENT_RE.findall(text)) if suffix == ".rs" else 0
        forbid_unsafe = "#![forbid(unsafe_code)]" in text if suffix == ".rs" else False
        deny_undoc = (
            "clippy::undocumented_unsafe_blocks" in text if suffix == ".rs" else False
        )
        res_str_cnt = len(RESULT_STRING_RE.findall(text)) if suffix == ".rs" else 0
        let_disc_cnt = len(LET_DISCARD_RE.findall(text)) if suffix == ".rs" else 0
        max_const_cnt = len(MAX_CONST_RE.findall(text))

        total_unsafe += unsafe_cnt
        total_safety_comments += safety_cnt
        total_result_string += res_str_cnt
        total_let_discard += let_disc_cnt
        total_max_consts += max_const_cnt

        if suffix == ".rs":
            rust_files += 1
            rust_loc += lines
            if forbid_unsafe:
                forbid_unsafe_files.append(rel_posix)
            elif unsafe_cnt == 0 and not is_non_logic:
                pure_safe_rust_unforbid.append(rel_posix)
            if deny_undoc:
                deny_undoc_unsafe_files.append(rel_posix)

        if not is_non_logic and lines > line_limit:
            oversized_files.append({"file": rel_posix, "lines": lines, "limit": line_limit})

        file_metrics.append(
            {
                "file": rel_posix,
                "lines": lines,
                "non_logic": is_non_logic,
                "unsafe": unsafe_cnt,
                "safety_comments": safety_cnt,
                "forbid_unsafe": forbid_unsafe,
                "deny_undocumented_unsafe": deny_undoc,
                "result_string": res_str_cnt,
                "let_discard": let_disc_cnt,
                "max_consts": max_const_cnt,
            }
        )

    workflows_dir = root / ".github" / "workflows"
    ci_workflows = (
        sorted(p.name for p in workflows_dir.glob("*.y*ml") if p.is_file())
        if workflows_dir.exists()
        else []
    )

    largest_logic = sorted(
        (m for m in file_metrics if not m["non_logic"]),
        key=lambda m: int(m["lines"]),
        reverse=True,
    )[:10]

    if total_loc >= 8000 or len(oversized_files) > 0 or total_unsafe >= 25:
        scope_verdict = "FULL_6_PLUS_1"
        scope_advice = (
            "Matches target battlefield (>=8,000 LOC, >1,500-line god-files, or dense FFI/unsafe). "
            "Proceed with full 6+1 Single-Lens Audit + 2-Stage Hybrid execution."
        )
    elif total_loc < 2000 and len(oversized_files) == 0 and total_unsafe < 10:
        scope_verdict = "OVERKILL_WARNING"
        scope_advice = (
            f"Small repo ({total_loc:,} LOC, 0 oversized files). Running 6+1 parallel subagents + "
            "worktrees is heavy on tokens and likely overkill; warn the user and suggest a deterministic "
            "linter + 1-pass spot check first, while honoring an explicit override if they still want full mode."
        )
    else:
        scope_verdict = "LITE_SINGLE_PASS"
        scope_advice = (
            f"Mid-sized repo ({total_loc:,} LOC, 0 oversized files). Default to a focused single-agent "
            "pass across the 2-3 highest-risk lenses unless the user explicitly asks for full 6+1."
        )

    return {
        "repo": str(root),
        "line_limit": line_limit,
        "summary": {
            "scope_verdict": scope_verdict,
            "scope_advice": scope_advice,
            "source_files": files_scanned,
            "total_loc": total_loc,
            "rust_files": rust_files,
            "rust_loc": rust_loc,
            "oversized_logic_files": len(oversized_files),
            "unsafe_blocks": total_unsafe,
            "safety_comments": total_safety_comments,
            "forbid_unsafe_modules": len(forbid_unsafe_files),
            "pure_safe_rust_missing_forbid": len(pure_safe_rust_unforbid),
            "deny_undocumented_unsafe_modules": len(deny_undoc_unsafe_files),
            "result_string_signatures": total_result_string,
            "let_discard_sites": total_let_discard,
            "max_bound_constants": total_max_consts,
            "ci_workflows": ci_workflows,
            "pii_hits": len(pii_hits),
        },
        "oversized_files": oversized_files,
        "largest_logic_files": largest_logic,
        "pure_safe_rust_missing_forbid": pure_safe_rust_unforbid,
        "pii_hits": pii_hits[:20],
    }


def print_report(report: dict[str, object]) -> None:
    s = report["summary"]
    assert isinstance(s, dict)
    print(f"=== Architecture Triage: {report['repo']} ===")
    print(f"Scope verdict: {s['scope_verdict']} — {s['scope_advice']}")
    print(
        f"Source files: {s['source_files']} | Total LOC: {s['total_loc']:,} "
        f"(Rust: {s['rust_files']} files, {s['rust_loc']:,} LOC)"
    )
    oversized_n = s["oversized_logic_files"]
    pii_n = s["pii_hits"]
    ceiling_status = "PASS (0 oversized)" if oversized_n == 0 else f"FAIL ({oversized_n} oversized)"
    pii_status = "PASS (0 hits)" if pii_n == 0 else f"FAIL ({pii_n} hits)"
    print(f"Production ceiling (<= {report['line_limit']} lines): {ceiling_status}")
    if s["rust_files"]:
        print(
            f"Rust safety ratchet: unsafe={s['unsafe_blocks']} | // SAFETY:={s['safety_comments']} | "
            f"#![forbid(unsafe_code)]={s['forbid_unsafe_modules']} | "
            f"pure-safe missing forbid={s['pure_safe_rust_missing_forbid']} | "
            f"deny(undocumented_unsafe)={s['deny_undocumented_unsafe_modules']}"
        )
        print(
            f"Error & bound signals: Result<_, String>={s['result_string_signatures']} | "
            f"let _ =={s['let_discard_sites']} | MAX_* constants={s['max_bound_constants']}"
        )
    print(f"CI workflows (.github/workflows): {s['ci_workflows'] or 'NONE'}")
    print(f"Zero-PII scan: {pii_status}")

    oversized = report["oversized_files"]
    if oversized:
        print("\nOversized production files:")
        for item in oversized:
            print(f"  - {item['file']} ({item['lines']} lines > {item['limit']})")

    largest = report["largest_logic_files"]
    if largest:
        print("\nTop production files by LOC:")
        for item in largest[:8]:
            print(f"  - {item['file']:44s} {item['lines']:5d} lines | unsafe={item['unsafe']:2d} | SAFETY={item['safety_comments']:2d}")

    unforbid = report["pure_safe_rust_missing_forbid"]
    if unforbid:
        print(f"\nPure-safe Rust modules ready for #![forbid(unsafe_code)] ({len(unforbid)}):")
        for f in unforbid[:12]:
            print(f"  - {f}")

    pii = report["pii_hits"]
    if pii:
        print("\nPII / hardcoded user-path hits:")
        for hit in pii:
            print(f"  - {hit['file']}:{hit['line']} -> {hit['match']}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only 0-token architecture triage for software-architecture-audit."
    )
    parser.add_argument("repo_root", type=pathlib.Path, help="Repository root directory to inspect")
    parser.add_argument("--line-limit", type=int, default=1500, help="Production file line ceiling (default: 1500)")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Return exit code 1 if oversized production files or PII hits exist",
    )
    args = parser.parse_args(argv)

    root = args.repo_root.resolve()
    if not root.is_dir():
        print(f"Error: repository directory not found: {root}", file=sys.stderr)
        return 2

    report = triage_repository(root, args.line_limit)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_report(report)

    summary = report["summary"]
    assert isinstance(summary, dict)
    if args.strict and (summary["oversized_logic_files"] > 0 or summary["pii_hits"] > 0):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
