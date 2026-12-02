"""Scan the repo for personal data before a commit. Prints every hit; exit 1 if any is not on the allow list.

  python tests/scan_personal_data.py [--terms FILE]

FILE has one private term per line (names, employers, cities). Keep it outside the repo.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATTERNS = {
    "email": r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
    "phone": r"(?<![\w.])\+?\d[\d ()-]{8,}\d(?![\w.])",
    "url": r"https?://[^\s\"'`<>)|\]]+",
    "user path": r"[A-Za-z]:\\+Users\\+\w+|/(?:home|Users)/\w+",
    "rupee amount": "\u20b9|\\bLPA\\b",
    "key/token": r"(?:sk-|ghp_|github_pat_|AKIA|AIza)[A-Za-z0-9_-]{10,}",
}
ALLOWED = [r"@example\.com$", r"555 ?010 ?1234|5550101234", r"^https?://[\w.-]*example\.com",
           r"^https?://www\.linkedin\.com/in/john-doe", r"^https?://www\.linkedin\.com/search/results/all/\?keywords=(<keyword)?",
           r"^https?://medium\.com/@johndoe", r"^https?://code\.claude\.com/docs", r"^https?://www\.python\.org/downloads/",
           r"^https?://(scripts\.sil\.org/OFL|www\.adobe\.com/)", r"^https?://github\.com/(speedyapply/JobSpy|Fonthausen/CrimsonPro|notofonts/noto-cjk)"]


def main():
    terms = []
    if "--terms" in sys.argv:
        terms = [t.strip() for t in Path(sys.argv[sys.argv.index("--terms") + 1]).read_text(encoding="utf-8").splitlines() if t.strip()]
    checks = {**PATTERNS, **{f"term '{t}'": re.escape(t) for t in terms}}
    bad = files = allowed = 0
    for f in sorted(ROOT.rglob("*")):
        if not f.is_file() or {".git", "venv", "__pycache__"} & set(f.parts):
            continue
        files += 1
        rel = f.relative_to(ROOT).as_posix()
        raw = f.read_bytes().decode("utf-8", errors="replace")
        # embedded fonts are binary noise: not searched as text
        text = re.sub(r"base64,[A-Za-z0-9+/=]{200,}", "base64,FONT", raw)
        for name, pat in checks.items():
            for m in re.finditer(pat, rel + "\n" + text, re.I if name.startswith("term") else 0):
                ok = not name.startswith("term") and any(re.search(a, m.group(0)) for a in ALLOWED)
                allowed += ok
                bad += not ok
                print(f"{'allowed' if ok else 'REVIEW '} {name:<14} {rel}: {m.group(0)[:100]}")
    print(f"\n{files} files scanned, {allowed} allowed hits, {bad} to review")
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main())
