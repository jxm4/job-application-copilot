"""Fill the placeholders in the shipped templates from profile.yaml and write the user's workspace.

  python compile_workspace.py --workspace DIR            create / refresh the workspace
  python compile_workspace.py --workspace DIR --check    only report missing profile answers

Safe to re-run. Generated scripts are overwritten; logs, CSVs, resume.yaml, the playbook, open questions
and the user's own Q&A in candidature.md are never overwritten.
"""
import argparse
import re
import shutil
import sys
from pathlib import Path

import yaml

PLUGIN = Path(__file__).resolve().parent.parent
TPL = PLUGIN / "templates" / "workspace"
BEGIN, END = "<!-- BEGIN PROFILE (generated) -->", "<!-- END PROFILE -->"
MISSING = "NOT PROVIDED (ask the user, never guess)"

REQUIRED = [
    "identity.name", "identity.email", "identity.phone", "targets.roles", "targets.max_years_required",
    "location.country", "location.cities", "logistics.notice_period", "logistics.compensation.currency",
    "logistics.compensation.expected", "logistics.work_authorisation.status", "pitch", "scoring.skills", "sources",
]
FOLDERS = ["output", "handoff", "backups", "Resumes/Master", "Resumes/Custom Resume", "Resumes/Google forms",
           "Resumes/LinkedIn Easy Apply"]
REFRESH = ["setup_env.bat", "setup_env.sh", "jobs.bat", "jobs.sh", "requirements.txt", "resume_template.html",
           "resume_base.json"]
KEEP = ["manual_jobs.csv", "open_questions.md", "applications_log.csv", "ats_playbook.md"]


def get(d, path, default=None):
    for k in path.split("."):
        if not isinstance(d, dict) or d.get(k) is None:
            return default
        d = d[k]
    return d


def missing_answers(p):
    return [k for k in REQUIRED if get(p, k) in (None, "", [], {})]


def word_regex(words):
    """Plain words/phrases -> one regex. An entry starting with 're:' is used as written."""
    parts = [w[3:] if w.startswith("re:") else r"(?<![a-z0-9])" + re.escape(w.lower()) + r"(?![a-z0-9])"
             for w in words or []]
    return "|".join(parts)


def script_values(p):
    inferred = p.get("inferred") or {}
    confirmed = bool(inferred.get("confirmed"))
    roles = get(p, "targets.roles", [])
    include = list(get(p, "targets.title_include", [])) or [r["title"] for r in roles]
    skills = dict(get(p, "scoring.skills", {}))
    if confirmed:                     # inferred criteria only count after the user has confirmed them
        include += inferred.get("adjacent_titles") or []
        for k in inferred.get("keywords") or []:
            skills.setdefault(k, 2)
    terms = list(dict.fromkeys(t for r in roles for t in (r.get("search_terms") or [r["title"]])))
    w = get(p, "scoring.weights", {})
    lv = get(p, "targets.seniority", {})
    return {
        "TITLE_FILTER": word_regex(include),
        "EXCLUDE_TITLE": word_regex(get(p, "targets.title_exclude", [])),
        "SEARCH_TERMS": terms,
        "CITIES": get(p, "location.cities", []),
        "COUNTRY": get(p, "location.country", ""),
        "INCLUDE_REMOTE": "remote" in get(p, "location.modes", []),
        "SOURCES": p.get("sources") or [],
        "JOBS_CSV": get(p, "run.jobs_csv", "jobs_all.csv"),
        "FULL_MATCH_YEARS": get(p, "targets.max_years_required"),
        "WEIGHTS": (w.get("experience", 50), w.get("skills", 35), w.get("seniority", 15)),
        "SKILLS": skills,
        "DOMAINS": get(p, "scoring.domains", {}),
        "PENALTIES": get(p, "scoring.penalties", {}),
        "MUST_HAVE": get(p, "targets.must_have", []),
        "DEAL_BREAKERS": get(p, "targets.deal_breakers", []),
        "TOO_SENIOR": lv.get("too_senior", []),
        "PREFERRED": lv.get("preferred", []),
        "JUNIOR": lv.get("junior", []),
    }


def fill_script(text, values):
    # one pass, so text coming from the profile is never treated as a placeholder
    return re.sub(r"__([A-Z][A-Z_]*[A-Z])__", lambda m: repr(values[m.group(1)]) if m.group(1) in values else m.group(0), text)


def fill_text(text, p):
    def sub(m):
        v = get(p, m.group(1))
        if v in (None, "", [], {}):
            return MISSING
        return ", ".join(map(str, v)) if isinstance(v, list) else str(v).strip()
    return re.sub(r"\{\{([a-z0-9_.]+)\}\}", sub, text)


def write_candidature(ws, p):
    new = fill_text((TPL / "candidature.example.md").read_text(encoding="utf-8"), p)
    target = ws / get(p, "answers.custom_qa", "candidature.md")
    if target.exists():               # refresh only the generated block; keep everything the user wrote
        old = target.read_text(encoding="utf-8")
        if BEGIN not in old or END not in old:
            print(f"NOT refreshed: {target.name} has no generated block markers. Profile facts there may be stale.")
            return
        block = new[new.index(BEGIN):new.index(END)]
        new = old[:old.index(BEGIN)] + block + old[old.index(END):]
    target.write_text(new, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", required=True)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    root = Path(a.workspace).expanduser().resolve()
    prof = root / "profile.yaml"
    if not prof.exists():
        sys.exit(f"No profile.yaml in {root}. Run setup first.")
    p = yaml.safe_load(prof.read_text(encoding="utf-8")) or {}
    gaps = missing_answers(p)
    if gaps:
        print("Missing in profile.yaml (ask the user):\n  - " + "\n  - ".join(gaps))
        return 1
    if a.check:
        print("profile.yaml: all required answers present")
        return 0

    ws = (root / (p.get("workspace") or ".")).resolve()
    for f in FOLDERS:
        (ws / f).mkdir(parents=True, exist_ok=True)
    values = script_values(p)
    for name in ("jobs.py", "score_jobs.py"):
        text = fill_script((TPL / f"{name}.tmpl").read_text(encoding="utf-8"), values)
        compile(text, name, "exec")   # never leave a broken script behind
        (ws / name).write_text(text, encoding="utf-8")
    for name in REFRESH:
        shutil.copyfile(TPL / name, ws / name)
    for name in KEEP:
        # the configured CSV names win over the shipped template names
        key = {"manual_jobs.csv": "run.manual_jobs_csv", "applications_log.csv": "run.applications_log"}.get(name)
        dest = ws / (get(p, key, name) if key else name)
        if not dest.exists():
            src = PLUGIN / "references" / name if name == "ats_playbook.md" else TPL / name
            shutil.copyfile(src, dest)
    write_candidature(ws, p)
    print(f"Workspace compiled: {ws}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
