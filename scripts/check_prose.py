#!/usr/bin/env python3
"""Guardrails for the prose skill repo.

Run before committing or pushing:

    python scripts/check_prose.py                # secrets/PII scan only
    python scripts/check_prose.py --sync         # also diff against the installed Hermes skill copy
    python scripts/check_prose.py --sync --apply # copy SYNC_PAIRS after a clean scan, then verify

Exit code 0 = clean, 1 = findings.

Private content rules live in `scripts/private-blocklist.local`
(untracked, gitignored): one case-insensitive substring per line. This
file never contains the entries themselves, because this file is
published. If the blocklist file is missing, the private-content check
is skipped with a warning; the generic secret scan still runs.
"""

import os
import re
import shutil
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

BINARY_EXT = {".png", ".jpg", ".gif", ".zip", ".exe", ".dll", ".pdf"}

SECRET_PATTERNS = [
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github-token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("github-pat", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("gitlab-pat", re.compile(r"\bglpat-[A-Za-z0-9_\-]{20,}\b")),
    ("anthropic-key", re.compile(r"\bsk-ant-[A-Za-z0-9_\-]{20,}\b")),
    ("openai-key", re.compile(r"\bsk-(?!ant-)[A-Za-z0-9_-]{20,}\b")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
    ("slack-token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("private-key-block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("bearer-token", re.compile(r"\bbearer\s+[A-Za-z0-9_\-\.]{25,}", re.I)),
    ("generic-assignment", re.compile(r"\b(api[_-]?key|secret|password|passwd|token)\b\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{16,}", re.I)),
]

BLOCKLIST_PATH = os.path.join(REPO, "scripts", "private-blocklist.local")

SYNC_PAIRS = [
    "SKILL.md",
    "README.md",
    "CHANGELOG.md",
    "THIRD_PARTY_NOTICES.md",
    "PROVENANCE.md",
    "LICENSE",
    "AGENTS.md",
    ".gitignore",
    "agents/openai.yaml",
    "assets/ste100-overview.png",
    "references/ai-tells.md",
    "references/ste80-rules.md",
    "references/word-swaps.md",
    "references/strict-mode.md",
    "references/worked-example.md",
    "references/user-facing-docs.md",
    "references/actionable-output.md",
    "references/text-at-scale.md",
    "references/pr-and-reviews.md",
    "references/slop-cues.md",
    "references/extending-checker.md",
    "scripts/ste_check.py",
    "scripts/check_prose.py",
]


def load_blocklist():
    if not os.path.exists(BLOCKLIST_PATH):
        return None
    entries = []
    with open(BLOCKLIST_PATH, encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line and not line.startswith("#"):
                entries.append(line)
    return entries


def iter_files():
    for root, dirs, files in os.walk(REPO):
        dirs[:] = [d for d in dirs if d not in {".git", "__pycache__", "node_modules"}]
        for name in files:
            path = os.path.join(root, name)
            rel = os.path.relpath(path, REPO).replace("\\", "/")
            yield rel, path


def scan_secrets():
    findings = []
    blocklist = load_blocklist()
    if blocklist is None:
        print("check_prose: WARNING no scripts/private-blocklist.local; private-content check skipped")
    for rel, path in iter_files():
        ext = os.path.splitext(rel)[1].lower()
        if ext in BINARY_EXT:
            continue
        if rel == "scripts/private-blocklist.local":
            continue
        try:
            with open(path, encoding="utf-8", errors="replace") as handle:
                text = handle.read()
        except OSError:
            findings.append(f"{rel}: unable to read")
            continue
        for label, pattern in SECRET_PATTERNS:
            for m in pattern.finditer(text):
                line = text[: m.start()].count("\n") + 1
                findings.append(f"{rel}:{line}  secret-shaped: {label}")
        if blocklist:
            for needle in blocklist:
                for m in re.finditer(re.escape(needle), text, re.I):
                    line = text[: m.start()].count("\n") + 1
                    findings.append(f"{rel}:{line}  forbidden content")
    return findings


def resolve_installed_dir():
    hermes = os.environ.get("HERMES_SKILLS_DIR")
    if hermes:
        return hermes
    home = os.path.expanduser("~")
    for cand in (
        os.path.join(home, "AppData", "Local", "hermes", "skills", "prose"),
        os.path.join(home, ".hermes", "skills", "prose"),
        os.path.join(home, ".local", "share", "hermes", "skills", "prose"),
    ):
        if os.path.isdir(cand):
            return cand
    return None


def _files_equal(a: str, b: str, rel: str) -> bool:
    ext = os.path.splitext(rel)[1].lower()
    if ext in BINARY_EXT:
        with open(a, "rb") as ha, open(b, "rb") as hb:
            return ha.read() == hb.read()
    with open(a, encoding="utf-8", errors="replace") as ha:
        ta = ha.read().replace("\r\n", "\n")
    with open(b, encoding="utf-8", errors="replace") as hb:
        tb = hb.read().replace("\r\n", "\n")
    return ta == tb


def check_sync():
    findings = []
    hermes = resolve_installed_dir()
    if not hermes:
        findings.append("sync: no installed skill copy found; pass HERMES_SKILLS_DIR to check")
        return findings
    if not os.path.isdir(hermes):
        findings.append("sync: installed skill directory missing")
        return findings
    for rel in SYNC_PAIRS:
        a = os.path.join(REPO, rel)
        b = os.path.join(hermes, rel)
        if not os.path.exists(a):
            findings.append(f"sync: repo file missing: {rel}")
            continue
        if not os.path.exists(b):
            findings.append(f"sync: installed copy missing: {rel}")
            continue
        if not _files_equal(a, b, rel):
            findings.append(f"sync: differs: {rel}")
    return findings


def apply_sync():
    findings = []
    hermes = resolve_installed_dir()
    if not hermes:
        findings.append("sync: no installed skill copy found; pass HERMES_SKILLS_DIR to apply")
        return findings
    if not os.path.isdir(hermes):
        findings.append("sync: installed skill directory missing")
        return findings
    for rel in SYNC_PAIRS:
        src = os.path.join(REPO, rel)
        dst = os.path.join(hermes, rel)
        if not os.path.exists(src):
            findings.append(f"sync: repo file missing: {rel}")
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
    return findings + check_sync()


def main():
    args = set(sys.argv[1:])
    if "--apply" in args and "--sync" not in args:
        print("check_prose: --apply requires --sync")
        return 1
    findings = scan_secrets()
    if "--apply" in args:
        if findings:
            findings.append("sync: refused to apply because secret scan reported findings")
        else:
            findings += apply_sync()
    elif "--sync" in args:
        findings += check_sync()
    if findings:
        print(f"check_prose: {len(findings)} finding(s)")
        for f in findings:
            print("  " + f)
        return 1
    print("check_prose: clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
