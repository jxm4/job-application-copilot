"""Start-of-run check. Prints one line per item; never fails silently.

  python preflight.py --workspace DIR

Exit 1 = cannot run (no profile, no resume, or required answers missing). Exit 0 = can run; a WARN line names
the steps to skip. Chrome tools and Gmail are connectors, so the agent checks those itself (see WORKFLOW.md).
Uses only the standard library until PyYAML is confirmed, so it works before setup_env has run.
"""
import argparse
import importlib.util
import sys
import time
from pathlib import Path

MODULES = {"yaml": "everything", "pandas": "job search and scoring", "jobspy": "job search (jobs.py)",
           "docx": "DOCX resume import and render", "pypdf": "PDF import and page checks", "playwright": "PDF resume render"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", required=True)
    root = Path(ap.parse_args().workspace).expanduser().resolve()
    stop = False

    def say(level, text):
        print(f"{level:<5} {text}")

    say("OK" if sys.version_info >= (3, 10) else "STOP", f"Python {sys.version.split()[0]} (needs 3.10+)")
    stop |= sys.version_info < (3, 10)
    have = {m: importlib.util.find_spec(m) is not None for m in MODULES}
    for m, use in MODULES.items():
        say("OK" if have[m] else "WARN", f"{m}" if have[m] else f"{m} missing - skip: {use}. Fix: run setup_env")
    prof = root / "profile.yaml"
    if not prof.exists():
        say("STOP", f"profile.yaml not found in {root}. Run /job-copilot:setup")
        return 1
    if not have["yaml"]:
        say("STOP", "cannot read profile.yaml without PyYAML. Run setup_env")
        return 1
    import yaml
    from compile_workspace import get, missing_answers
    p = yaml.safe_load(prof.read_text(encoding="utf-8")) or {}
    gaps = missing_answers(p)
    say("STOP" if gaps else "OK", "profile.yaml" + (" is missing: " + ", ".join(gaps) if gaps else ""))
    stop |= bool(gaps)
    ws = (root / (p.get("workspace") or ".")).resolve()

    res = ws / get(p, "resume.source", "resume.yaml")
    say("OK" if res.exists() else "STOP", f"{res.name}" + ("" if res.exists() else " not found. Run /job-copilot:setup"))
    stop |= not res.exists()
    pdfs = list((ws / "Resumes" / "Master").rglob("*.pdf"))
    say("OK" if pdfs else "STOP", f"{len(pdfs)} rendered master resume(s)" + ("" if pdfs else ". Run /job-copilot:resume render"))
    stop |= not pdfs
    if pdfs and res.exists() and min(f.stat().st_mtime for f in pdfs) < res.stat().st_mtime:
        say("WARN", "a rendered resume is older than resume.yaml. Run /job-copilot:resume render")

    for f in ("jobs.py", "score_jobs.py"):
        ok = (ws / f).exists()
        stale = ok and (ws / f).stat().st_mtime < prof.stat().st_mtime
        say("OK" if ok and not stale else "WARN",
            f if ok and not stale else f"{f} is {'older than profile.yaml' if ok else 'missing'} - run compile_workspace.py")
    jobs = ws / get(p, "run.jobs_csv", "jobs_all.csv")
    if not jobs.exists():
        say("WARN", f"{jobs.name} missing - run jobs.bat / jobs.sh. Only manual jobs can be processed")
    else:
        hours = (time.time() - jobs.stat().st_mtime) / 3600
        say("WARN" if hours > 24 else "OK", f"{jobs.name} is {hours:.0f} h old" + (" - run jobs.bat / jobs.sh for fresh jobs" if hours > 24 else ""))
    if not (p.get("inferred") or {}).get("confirmed"):
        say("WARN", "inferred criteria not confirmed yet - ask the user to review `inferred:` in profile.yaml")
    return int(stop)


if __name__ == "__main__":
    sys.exit(main())
