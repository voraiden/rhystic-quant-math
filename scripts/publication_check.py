"""Fail if files about to be published contain secrets, personal data or restricted content.

Usage: python scripts/publication_check.py [--history]

Checks tracked and untracked-but-not-ignored files. With --history it also scans
every commit. It is a pattern check: it reduces risk but cannot prove a file is safe.
"""

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_BYTES = 2_000_000
BLOCKED_SUFFIXES = {".pem", ".key", ".p12", ".pfx", ".parquet", ".sqlite", ".db", ".xlsx", ".zip"}

PATTERNS = {
    "GitHub token": r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})",
    "API secret key": r"\bsk-[A-Za-z0-9_-]{20,}",
    "AWS access key": r"\bAKIA[0-9A-Z]{16}\b",
    "Slack token": r"\bxox[abprs]-[A-Za-z0-9-]{10,}",
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "hard-coded credential": r"(?i)(?:api[_-]?key|secret|password|token)\s*[:=]\s*[\"'][^\"'\s]{12,}[\"']",
    "local user path": r"(?i)(?:[A-Z]:\\+Users\\+|/Users/|/home/)(?!runner\b)[A-Za-z0-9._-]+",
    "email address": r"\b[A-Za-z0-9._%+-]+@(?!users\.noreply\.github\.com|anthropic\.com|example\.(?:com|org))[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b",
}


def scan_text(text):
    """Return the names of the patterns found in `text`."""
    return [name for name, pattern in PATTERNS.items() if re.search(pattern, text)]


def blocked_name(path):
    p = Path(path)
    env_file = p.name == ".env" or p.name.startswith(".env.")
    return env_file or p.suffix.lower() in BLOCKED_SUFFIXES


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout.decode("utf-8", "replace")


def main(argv):
    problems = []
    files = [f for f in git("ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0") if f]
    checked = 0
    for name in files:
        path = ROOT / name
        if not path.is_file():
            continue
        checked += 1
        if blocked_name(name):
            problems.append(f"{name}: restricted file type")
        if path.stat().st_size > MAX_BYTES:
            problems.append(f"{name}: larger than {MAX_BYTES} bytes")
        data = path.read_bytes()
        if b"\0" not in data[:8000]:
            problems += [f"{name}: {hit}" for hit in scan_text(data.decode("utf-8", "replace"))]
    if "--history" in argv:
        # %ae and %ce put author and committer emails under the same checks as content.
        log = git("log", "--all", "-p", "--no-color", "--no-ext-diff", "--format=commit %H %ae %ce%n%B")
        problems += [f"history: {hit}" for hit in scan_text(log)]
        names = git("log", "--all", "--name-only", "--format=").splitlines()
        problems += [f"history: restricted file {n}" for n in sorted(set(names)) if n and blocked_name(n)]
    for problem in problems:
        print(problem)
    print(f"publication check: {checked} files, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
