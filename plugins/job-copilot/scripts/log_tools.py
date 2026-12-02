"""Deterministic work on the applications log (the single source of truth).

  python log_tools.py --workspace DIR sync      filled -> submitted, then add new jobs (step 1 and 2)
  python log_tools.py --workspace DIR views     rebuild output/*.csv and the tab-opener files (steps 6b, 7)

Every command backs the log up to backups/ before changing it.
"""
import argparse
import csv
import re
import shutil
import sys
from datetime import date, datetime
from pathlib import Path

import yaml

COLS = ["job_id", "company", "title", "linkedin_url", "date_found", "status", "ats", "apply_url", "notes",
        "submitted_on", "fit_score", "fit_notes", "opened_on", "track"]
DONE_ELSEWHERE = {"filled", "submitted", "drafted"}
TODAY = date.today().isoformat()


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def url_key(u):
    m = re.search(r"linkedin\.com/.*?(\d{8,})", u or "")
    return "li:" + m.group(1) if m else (u or "").strip().lower().split("#")[0].rstrip("/")


def keys(row):
    ks = {url_key(row.get(c)) for c in ("job_id", "linkedin_url", "apply_url", "job_url", "url")} - {""}
    if norm(row.get("company")) and norm(row.get("title")):
        ks.add(f"{norm(row['company'])}|{norm(row['title'])}")
    return ks


def read(path):
    if not path.exists():
        return []
    csv.field_size_limit(10 ** 9)
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write(path, rows, cols):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, cols, extrasaction="ignore", restval="")
        w.writeheader()
        w.writerows(rows)


def score(row):
    try:
        return float(row.get("fit_score") or -1)
    except ValueError:
        return -1


def track_for(title, roles):
    t = norm(title)
    best = [r for r in roles if norm(r["title"]) in t]
    return max(best, key=lambda r: len(r["title"])).get("track", "") if best else "other"


def sync(ws, p, log_path):
    run, log = p.get("run") or {}, read(log_path)
    submitted = 0
    if run.get("auto_submit_filled", True):
        for r in log:
            if r["status"] == "filled":
                r["status"] = "submitted"
                r["notes"] = (r["notes"] + "; " if r["notes"] else "") + "auto-submitted (filled by the copilot)"
                submitted += 1
    seen = set().union(*(keys(r) for r in log)) if log else set()
    other = {k: r["status"] for f in run.get("other_logs") or [] for r in read(ws / f)
             if r.get("status") in DONE_ELSEWHERE for k in keys(r)}
    intake = [dict(r, _manual=False) for r in read(ws / run.get("jobs_csv", "jobs_all.csv"))]
    intake += [dict(r, _manual=True) for r in read(ws / run.get("manual_jobs_csv", "manual_jobs.csv")) if r.get("url")]
    added = dup = 0
    for r in intake:
        ks = keys(r)
        if ks & seen:
            continue
        seen |= ks
        url = r.get("url") if r["_manual"] else r.get("job_url")
        li = "linkedin.com" in (url or "").lower()
        row = {"job_id": url or r.get("id", ""), "company": r.get("company", ""), "title": r.get("title", ""),
               "linkedin_url": url if li else "", "date_found": TODAY, "status": "new",
               "apply_url": r.get("job_url_direct") or "", "fit_score": r.get("fit_score", ""),
               "fit_notes": r.get("fit_notes", ""), "track": track_for(r.get("title"), p["targets"]["roles"]),
               "notes": "; ".join(x for x in ("source: manual" if r["_manual"] else "", r.get("notes", "")) if x)}
        hit = next((other[k] for k in ks if k in other), None)
        if hit:
            row["status"] = "duplicate"
            row["notes"] = (row["notes"] + "; " if row["notes"] else "") + f"in other log: {hit}"
            dup += 1
        else:
            added += 1
        log.append(row)
    write(log_path, log, COLS)
    new = sorted((r for r in log if r["status"] == "new"), key=lambda r: (-score(r), r["date_found"]))
    cap = int(run.get("jobs_per_run", 30))
    print(f"filled->submitted: {submitted}  added: {added}  duplicates in other logs: {dup}")
    print(f"To process this run: {min(cap, len(new))} (cap {cap}); waiting for a later run: {max(0, len(new) - cap)}")
    for r in new[:cap]:
        print(f"  {r['fit_score'] or '-':>5}  {r['title']} @ {r['company']}  [{r['track']}]")


def safe_url(u):
    """Only plain http(s) URLs reach a shell file; anything with quoting characters is refused."""
    return u if re.fullmatch(r"https?://[^\s\"'`<>|\\^$;()!]+", u or "") else None


def openers(ws, name, urls, block):
    good = [u for u in urls if safe_url(u)]
    for u in set(urls) - set(good):
        print(f"NOT added to {name} opener (unusual characters, open by hand): {u}")
    blocks = [good[i:i + block] for i in range(0, len(good), block)]
    bat = ["@echo off"] + ["start chrome --new-window " + " ".join('"' + u.replace("%", "%%") + '"' for u in b) for b in blocks]
    (ws / f"open_{name}_jobs.bat").write_text("\r\n".join(bat) + "\r\n", encoding="utf-8", newline="")
    sh = ["#!/bin/sh", 'if [ "$(uname)" = Darwin ]; then o() { open -a "Google Chrome" "$@"; }',
          "else o() { google-chrome --new-window \"$@\"; }; fi"] + ["o " + " ".join(f"'{u}'" for u in b) for b in blocks]
    (ws / f"open_{name}_jobs.sh").write_text("\n".join(sh) + "\n", encoding="utf-8", newline="\n")


def views(ws, p, log_path):
    log = read(log_path)
    found = [r for r in log if r["status"] in ("filled", "needs_login", "submitted") and r["apply_url"]
             and "linkedin.com" not in r["apply_url"]]
    li = [r for r in log if r["status"] == "linkedin"]
    write(ws / "output/jobs_found.csv", found, ["company", "title", "track", "status", "fit_score", "apply_url", "notes"])
    write(ws / "output/linkedin_jobs.csv", li, ["company", "title", "track", "status", "fit_score", "linkedin_url", "notes"])
    block = int((p.get("run") or {}).get("login_tab_block", 20))
    login = sorted((r for r in log if r["status"] == "needs_login" and not r["opened_on"] and r["apply_url"]),
                   key=score, reverse=True)
    openers(ws, "linkedin", [r["linkedin_url"] for r in li if r["linkedin_url"]], block)
    openers(ws, "login", [r["apply_url"] for r in login], block)
    print(f"views: {len(found)} found, {len(li)} linkedin; login jobs not yet opened: {len(login)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", required=True)
    ap.add_argument("command", choices=["sync", "views"])
    a = ap.parse_args()
    root = Path(a.workspace).expanduser().resolve()
    p = yaml.safe_load((root / "profile.yaml").read_text(encoding="utf-8"))
    ws = (root / (p.get("workspace") or ".")).resolve()
    log_path = ws / ((p.get("run") or {}).get("applications_log") or "applications_log.csv")
    if log_path.exists():
        (ws / "backups").mkdir(exist_ok=True)
        shutil.copyfile(log_path, ws / "backups" / f"applications_log.{datetime.now():%Y%m%d_%H%M%S}.csv")
    {"sync": sync, "views": views}[a.command](ws, p, log_path)


if __name__ == "__main__":
    sys.exit(main())
