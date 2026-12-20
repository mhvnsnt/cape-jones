#!/usr/bin/env python3
"""Verbatim log append + check gate (owner law 2026-12-20 13:13 CST).

Every turn: owner exact words + agent exact visible reply appended
word-for-word to docs/verbatim-log/<chat-slug>.md and landed on main
same session. Only secret VALUES are redacted, ever.

Append:
  python3 tools/verbatim_log.py append --chat <slug> --role user|assistant \
      --at 2026-12-20T13:13:16-06:00 --file exact.txt   (or stdin)
Check:
  python3 tools/verbatim_log.py check docs/verbatim-log/<file>.md [...]
Exit 0 = PASS, 1 = FAIL (fix before landing, never land red).
"""
import argparse, hashlib, re, sys
from pathlib import Path

SECRET_PATTERNS = [
    re.compile(r"\b(gho|ghp|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"(?i)\b(password|passwd|api[_ -]?key|secret|token)\s*[:=]\s*\S+"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
]
HEADER = re.compile(
    r"^## seq=(?P<seq>\S+) role=(?P<role>user|assistant) at=(?P<at>\S+)"
    r"(?: chars=(?P<chars>\d+) sha256=(?P<sha>[0-9a-f]{64}))?[ \t]*$", re.M)


def find_secrets(text):
    return [p.pattern for p in SECRET_PATTERNS if p.search(text)]


def redact(text):
    n = 0
    for p in SECRET_PATTERNS:
        text, k = p.subn("[REDACTED-SECRET]", text)
        n += k
    return text, n


def cmd_append(a):
    text = Path(a.file).read_text(encoding="utf-8") if a.file else sys.stdin.read()
    text = text.rstrip("\n")
    if not text.strip():
        print("FAIL empty text, nothing appended"); return 1
    hits = find_secrets(text)
    if hits and not a.redact:
        print(f"FAIL secret pattern(s) {hits}; re-run with --redact to "
              "replace secret VALUES with [REDACTED-SECRET]"); return 1
    n_red = 0
    if hits:
        text, n_red = redact(text)
    root = Path(a.root)
    path = root / "docs" / "verbatim-log" / f"{a.chat}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(f"# Verbatim log: {a.chat}\n\nOwner law 2026-12-20 "
                        "13:13 CST: every turn exact, see README.md in "
                        "this folder.\n\n", encoding="utf-8")
    sha = hashlib.sha256(text.encode()).hexdigest()
    entry = (f"## seq={a.seq} role={a.role} at={a.at} "
             f"chars={len(text)} sha256={sha}\n\n{text}\n\n---\n\n")
    with path.open("a", encoding="utf-8") as f:
        f.write(entry)
    print(f"PASS appended role={a.role} chars={len(text)} sha256={sha[:16]} "
          f"redactions={n_red} -> {path}")
    return 0


def check_file(path):
    raw = Path(path).read_text(encoding="utf-8")
    errors, entries = [], list(HEADER.finditer(raw))
    if not entries:
        errors.append("no entries found")
    for i, m in enumerate(entries):
        start = m.end()
        if raw[start:start + 2] == "\n\n":
            start += 2
        end = entries[i + 1].start() if i + 1 < len(entries) else len(raw)
        body = raw[start:end]
        if body.endswith("\n\n---\n\n"):
            body = body[:-7]
        elif body.endswith("\n\n---\n"):
            body = body[:-6]
        else:
            body = body.rstrip("\n")
            if body.endswith("---"):
                body = body[:-3].rstrip("\n")
        if m.group("chars") is not None:
            if len(body) != int(m.group("chars")):
                errors.append(f"seq={m.group('seq')} chars {len(body)} != "
                              f"header {m.group('chars')}")
            sha = hashlib.sha256(body.encode()).hexdigest()
            if sha != m.group("sha"):
                errors.append(f"seq={m.group('seq')} sha256 mismatch")
        hits = find_secrets(body)
        if hits:
            errors.append(f"seq={m.group('seq')} secret pattern {hits}")
    roles = {}
    for m in entries:
        roles[m.group("role")] = roles.get(m.group("role"), 0) + 1
    return entries, roles, errors


def cmd_check(a):
    ok = True
    for f in a.files:
        entries, roles, errors = check_file(f)
        status = "PASS" if not errors else "FAIL"
        ok = ok and not errors
        print(f"{status} {f}: entries={len(entries)} roles={roles}")
        for e in errors:
            print(f"  FAIL {e}")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("append")
    p.add_argument("--chat", required=True, help="chat slug, file name stem")
    p.add_argument("--role", required=True, choices=["user", "assistant"])
    p.add_argument("--at", required=True, help="ISO8601 timestamp of the turn")
    p.add_argument("--seq", default="turn", help="record seq if known")
    p.add_argument("--file", help="file with exact text; default stdin")
    p.add_argument("--root", default=".", help="repo root")
    p.add_argument("--redact", action="store_true",
                   help="replace secret VALUES with [REDACTED-SECRET]")
    p.set_defaults(fn=cmd_append)
    p = sub.add_parser("check")
    p.add_argument("files", nargs="+")
    p.set_defaults(fn=cmd_check)
    a = ap.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
