#!/usr/bin/env python3
"""Fail-closed publication guard for pre-commit, commit-msg, pre-push, and repo audits."""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

HOOKS_DIR = Path(__file__).resolve().parent
PATTERNS_LOCAL = HOOKS_DIR / "patterns.local"

# Paths that must never be committed to this public repository.
BLOCKED_PATH_PREFIXES = (
    "docs/plans/",
    "evals/",
    "tests/",
)
BLOCKED_PATH_EXACT = {
    ".githooks/patterns.local",
    ".claude/settings.local.json",
    "NEXT.md",
    "TASK.md",
    "PROJECT.md",
    "HANDOFF.md",
}
BLOCKED_PATH_SEGMENTS = {
    ".DS_Store",
    ".voice",
    ".design",
    "__pycache__",
}
BLOCKED_BASENAME_PATTERNS = (
    re.compile(r"^\.env(?:\..+)?$", re.IGNORECASE),
    re.compile(r"\.(?:pem|key|p12|pfx|pyc)$", re.IGNORECASE),
)

# Files whose own source legitimately contains regex pattern definitions.
SELF_EXEMPT_CONTENT = {
    ".githooks/guard.py",
}

ALLOWLIST_EMAIL_TOKENS = (
    "noreply@anthropic.com",
    "@users.noreply.github.com",
)

GENERIC_RULES: list[tuple[str, re.Pattern[str]]] = [
    ("figma-url-key", re.compile(r"figma\.com/(?:design|file|board|slides|proto|deck|make|site|buzz|files)/[A-Za-z0-9]{15,}", re.IGNORECASE)),
    ("figma-rest-key", re.compile(r"api\.figma\.com/v1/(?:files|images)/[A-Za-z0-9]{15,}", re.IGNORECASE)),
    ("figma-lib-key", re.compile(r"\blk-[0-9a-f]{20,}\b", re.IGNORECASE)),
    ("figma-var-hash", re.compile(r"Variable(?:Collection)?Id:[0-9a-f]{20,}/", re.IGNORECASE)),
    ("figma-style-key", re.compile(r"\bS:[0-9a-f]{40},", re.IGNORECASE)),
    ("figma-node-id", re.compile(r"(?:#|;|(?<![0-9A-Za-z_-]))\d{3,}:\d+")),
    ("uuid-v4", re.compile(r"\b(?!00000000-0000-4000-8000-000000000000\b)[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}\b", re.IGNORECASE)),
    ("secret-token", re.compile(
        r"\b(?:figd_[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|"
        r"glpat-[A-Za-z0-9_-]{20,}|sk-ant-[A-Za-z0-9_-]{20,}|xox[abpeor]-[A-Za-z0-9-]{10,}|"
        r"A(?:KIA|SIA)[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35})\b|"
        r"(?<![A-Za-z0-9_-])sk-(?:proj-|svcacct-|admin-)?[A-Za-z0-9]{20,}\b|"
        r"hooks\.slack\.com/services/|"
        r"-----BEGIN [A-Z ]*PRIVATE KEY-----"
    )),
    ("local-path", re.compile(r"(?:^|[\s\"'`(\[])(?:/Users/[A-Za-z0-9._-]+/|/home/[A-Za-z0-9._-]+/|C:\\Users\\[A-Za-z0-9._-]+\\|~/DevGIT/)")),
    ("session-url", re.compile(r"Claude-Session:|claude\.ai/code/session_[A-Za-z0-9_-]+", re.IGNORECASE)),
    ("machine-hostname", re.compile(r"\bMacBook-[A-Za-z0-9_-]+", re.IGNORECASE)),
]
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
COMMIT_MSG_EXTRA_RULES: list[tuple[str, re.Pattern[str]]] = [
    ("eod-subject", re.compile(r"^\s*eod:\s+", re.IGNORECASE)),
]


def git(*args: str, binary: bool = False) -> str | bytes:
    proc = subprocess.run(["git", *args], capture_output=True)
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"git {' '.join(args)} failed (exit {proc.returncode}): {err}")
    return proc.stdout if binary else proc.stdout.decode("utf-8", errors="replace")


def load_local_patterns() -> list[tuple[str, re.Pattern[str]]]:
    if not PATTERNS_LOCAL.exists():
        if os.environ.get("GUARD_ALLOW_NO_LOCAL") == "1":
            return []
        raise RuntimeError(
            f"Missing {PATTERNS_LOCAL}. Copy .githooks/patterns.example to .githooks/patterns.local "
            "(or set GUARD_ALLOW_NO_LOCAL=1 if running outside your workstation)."
        )
    rules: list[tuple[str, re.Pattern[str]]] = []
    raw = PATTERNS_LOCAL.read_text(encoding="utf-8")
    for idx, line in enumerate(raw.splitlines(), 1):
        cleaned = line.strip().strip("|")
        if not cleaned or cleaned.startswith("#"):
            continue
        # Remove empty alternatives like "a||b" that would match every string.
        parts = [p for p in cleaned.split("|") if p != ""]
        if not parts:
            continue
        expr = "|".join(parts)
        try:
            rules.append((f"patterns.local:{idx}", re.compile(expr, re.IGNORECASE | re.UNICODE)))
        except re.error as exc:
            raise RuntimeError(f"Invalid regex in {PATTERNS_LOCAL}:{idx}: {exc}") from exc
    return rules


def check_path(rel_path: str, rules: list[tuple[str, re.Pattern[str]]]) -> list[str]:
    norm = rel_path.replace("\\", "/")
    while norm.startswith("./"):
        norm = norm[2:]
    hits: list[str] = []
    if norm in BLOCKED_PATH_EXACT:
        hits.append(f"{norm}: [blocked-path]")
    for prefix in BLOCKED_PATH_PREFIXES:
        if norm.startswith(prefix):
            hits.append(f"{norm}: [blocked-path:{prefix}]")
    parts = norm.split("/")
    for seg in parts:
        if seg in BLOCKED_PATH_SEGMENTS:
            hits.append(f"{norm}: [blocked-segment:{seg}]")
    basename = parts[-1]
    for pat in BLOCKED_BASENAME_PATTERNS:
        if pat.search(basename):
            hits.append(f"{norm}: [blocked-filename]")
    for name, pat in rules:
        if pat.search(norm):
            hits.append(f"{norm}: [path:{name}]")
    return hits


def scan_line(text: str, rules: list[tuple[str, re.Pattern[str]]], extra: list[tuple[str, re.Pattern[str]]] | None = None) -> list[str]:
    matched: list[str] = []
    for name, pat in rules:
        if pat.search(text):
            matched.append(name)
    if extra:
        for name, pat in extra:
            if pat.search(text):
                matched.append(name)
    # Check emails after removing only exact allowlisted noreply addresses (never drop the whole line).
    scrubbed = text
    for tok in ALLOWLIST_EMAIL_TOKENS:
        scrubbed = re.sub(rf"[A-Za-z0-9._%+-]*{re.escape(tok)}", "", scrubbed, flags=re.IGNORECASE)
    if EMAIL_RE.search(scrubbed):
        matched.append("email")
    return matched


def preview(text: str, limit: int = 100) -> str:
    s = text.strip().replace("\t", " ")
    return s if len(s) <= limit else s[:limit] + "…"


def scan_unified_diff(diff_text: str, rules: list[tuple[str, re.Pattern[str]]], label_prefix: str = "") -> list[str]:
    hits: list[str] = []
    current_file: str | None = None
    in_hunk = False
    line_no = 0
    for raw_line in diff_text.splitlines():
        if raw_line.startswith("diff --git "):
            current_file = None
            in_hunk = False
            continue
        if raw_line.startswith("+++ "):
            target = raw_line[4:]
            if target == "/dev/null":
                current_file = None
            else:
                current_file = target[2:] if target.startswith("b/") else target
            in_hunk = False
            continue
        if raw_line.startswith("@@ "):
            m = re.search(r"\+(\d+)", raw_line)
            line_no = int(m.group(1)) if m else 1
            in_hunk = True
            continue
        if not in_hunk or current_file is None:
            continue
        if raw_line.startswith("+"):
            content = raw_line[1:]
            if current_file not in SELF_EXEMPT_CONTENT:
                matched = scan_line(content, rules)
                if matched:
                    loc = f"{label_prefix}{current_file}:{line_no}"
                    hits.append(f"{loc} [{', '.join(matched)}]: {preview(content)}")
            line_no += 1
        elif not raw_line.startswith("-"):
            line_no += 1
    return hits


def scan_commit_message(msg: str, rules: list[tuple[str, re.Pattern[str]]], source: str) -> list[str]:
    hits: list[str] = []
    lines = msg.splitlines()
    for idx, line in enumerate(lines, 1):
        if line.startswith("# ------------------------ >8 ------------------------"):
            break
        if line.startswith("#"):
            continue
        extra = COMMIT_MSG_EXTRA_RULES if idx == 1 else None
        matched = scan_line(line, rules, extra=extra)
        if matched:
            hits.append(f"{source}:{idx} [{', '.join(matched)}]: {preview(line)}")
    return hits


def run_check_links() -> int:
    proc = subprocess.run([sys.executable, str(HOOKS_DIR / "check-links.py")])
    return proc.returncode


def cmd_pre_commit(rules: list[tuple[str, re.Pattern[str]]]) -> int:
    hits: list[str] = []
    raw_names = git("diff", "--cached", "--name-only", "-z", "--diff-filter=ACMR", binary=True)
    paths = [p.decode("utf-8", errors="replace") for p in raw_names.split(b"\x00") if p]
    for p in paths:
        hits.extend(check_path(p, rules))
    diff_text = git("diff", "--cached", "--no-color", "--no-ext-diff", "--no-textconv", "--no-renames", "-U0")
    hits.extend(scan_unified_diff(diff_text, rules))
    if hits:
        report_block("pre-commit", hits)
        return 1
    return run_check_links()


def cmd_commit_msg(msg_file: str, rules: list[tuple[str, re.Pattern[str]]]) -> int:
    msg = Path(msg_file).read_text(encoding="utf-8", errors="replace")
    hits = scan_commit_message(msg, rules, "commit-msg")
    if hits:
        report_block("commit-msg", hits)
        return 1
    return 0


def cmd_pre_push(rules: list[tuple[str, re.Pattern[str]]]) -> int:
    zero = "0" * 40
    commits_to_check: list[str] = []
    seen: set[str] = set()
    for line in sys.stdin.read().splitlines():
        parts = line.split()
        if len(parts) != 4:
            continue
        _, local_sha, _, remote_sha = parts
        if local_sha == zero:
            continue
        if remote_sha == zero:
            rev_range = [local_sha, "--not", "--remotes"]
        else:
            # Verify remote_sha is an ancestor (non-force push); on force push scan local commits not in other remotes or full range.
            anc = subprocess.run(["git", "merge-base", "--is-ancestor", remote_sha, local_sha])
            if anc.returncode == 0:
                rev_range = [f"{remote_sha}..{local_sha}"]
            else:
                rev_range = [local_sha]
        shas = [s for s in git("rev-list", *rev_range).splitlines() if s]
        for sha in shas:
            if sha not in seen:
                seen.add(sha)
                commits_to_check.append(sha)

    hits: list[str] = []
    for sha in commits_to_check:
        short = sha[:7]
        meta = git("show", "-s", "--format=%ae%n%ce%n%B", sha)
        meta_lines = meta.splitlines()
        author_email, committer_email = meta_lines[0], meta_lines[1]
        body = "\n".join(meta_lines[2:])
        for role, em in (("author-email", author_email), ("committer-email", committer_email)):
            if em.lower().endswith("@users.noreply.github.com") or em.lower() == "noreply@anthropic.com":
                continue
            m = scan_line(em, rules)
            if m:
                hits.append(f"{short} {role} [{', '.join(m)}]: {em}")
        hits.extend(scan_commit_message(body, rules, f"{short} commit-msg"))
        raw_paths = git("diff-tree", "--no-commit-id", "--name-only", "-r", "--root", "-z", "--diff-filter=ACMR", sha, binary=True)
        for p in (b.decode("utf-8", errors="replace") for b in raw_paths.split(b"\x00") if b):
            for h in check_path(p, rules):
                hits.append(f"{short} {h}")
        diff_text = git("show", "--no-color", "--no-ext-diff", "--no-textconv", "--no-renames", "-U0", "--format=", sha)
        hits.extend(scan_unified_diff(diff_text, rules, label_prefix=f"{short} "))

    if hits:
        report_block("pre-push", hits)
        return 1
    return run_check_links()


def cmd_scan_tree(rules: list[tuple[str, re.Pattern[str]]]) -> int:
    hits: list[str] = []
    raw_names = git("ls-files", "-z", binary=True)
    paths = [p.decode("utf-8", errors="replace") for p in raw_names.split(b"\x00") if p]
    for p in paths:
        hits.extend(check_path(p, rules))
        if p in SELF_EXEMPT_CONTENT or not Path(p).is_file():
            continue
        data = Path(p).read_bytes()
        if b"\x00" in data:
            continue
        for idx, line in enumerate(data.decode("utf-8", errors="replace").splitlines(), 1):
            matched = scan_line(line, rules)
            if matched:
                hits.append(f"{p}:{idx} [{', '.join(matched)}]: {preview(line)}")
    if hits:
        report_block("scan-tree", hits)
        return 1
    print(f"OK scan-tree: {len(paths)} tracked files clean.")
    return 0


def cmd_scan_history(rules: list[tuple[str, re.Pattern[str]]]) -> int:
    hits: list[str] = []
    shas = [s for s in git("rev-list", "--all").splitlines() if s]
    for sha in shas:
        short = sha[:7]
        meta = git("show", "-s", "--format=%ae%n%ce%n%B", sha)
        meta_lines = meta.splitlines()
        author_email, committer_email = meta_lines[0], meta_lines[1]
        body = "\n".join(meta_lines[2:])
        for role, em in (("author-email", author_email), ("committer-email", committer_email)):
            if em.lower().endswith("@users.noreply.github.com") or em.lower() == "noreply@anthropic.com":
                continue
            m = scan_line(em, rules)
            if m:
                hits.append(f"{short} {role} [{', '.join(m)}]: {em}")
        hits.extend(scan_commit_message(body, rules, f"{short} commit-msg"))
        raw_paths = git("diff-tree", "--no-commit-id", "--name-only", "-r", "--root", "-z", "--diff-filter=ACMR", sha, binary=True)
        for p in (b.decode("utf-8", errors="replace") for b in raw_paths.split(b"\x00") if b):
            for h in check_path(p, rules):
                hits.append(f"{short} {h}")
        diff_text = git("show", "--no-color", "--no-ext-diff", "--no-textconv", "--no-renames", "-U0", "--format=", sha)
        hits.extend(scan_unified_diff(diff_text, rules, label_prefix=f"{short} "))
    if hits:
        report_block("scan-history", hits)
        return 1
    print(f"OK scan-history: {len(shas)} commits clean.")
    return 0


def report_block(stage: str, hits: list[str]) -> None:
    print(f"✖ {stage}: blocked — {len(hits)} privacy/hygiene hit(s):", file=sys.stderr)
    for h in hits[:30]:
        print("  " + h, file=sys.stderr)
    if len(hits) > 30:
        print(f"  ... and {len(hits) - 30} more", file=sys.stderr)
    print("Scrub them before committing/pushing.", file=sys.stderr)


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: guard.py <pre-commit|commit-msg|pre-push|scan-tree|scan-history> [args]", file=sys.stderr)
        return 2
    mode = sys.argv[1]
    try:
        rules = list(GENERIC_RULES) + load_local_patterns()
        if mode == "pre-commit":
            return cmd_pre_commit(rules)
        if mode == "commit-msg":
            if len(sys.argv) < 3:
                raise RuntimeError("commit-msg requires message file path")
            return cmd_commit_msg(sys.argv[2], rules)
        if mode == "pre-push":
            return cmd_pre_push(rules)
        if mode == "scan-tree":
            return cmd_scan_tree(rules)
        if mode == "scan-history":
            return cmd_scan_history(rules)
        raise RuntimeError(f"Unknown mode: {mode}")
    except Exception as exc:
        print(f"✖ guard ({mode}): failed closed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
