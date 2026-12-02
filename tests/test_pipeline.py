"""Offline smoke test with fake data: compile, filter, dedupe, score, sync. Run with the workspace venv Python.

  python tests/test_pipeline.py
"""
import csv
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PL = ROOT / "plugins" / "job-copilot"


def run(*args):
    r = subprocess.run([sys.executable, "-B", *map(str, args)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout


def rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


for manifest in (ROOT / ".claude-plugin/marketplace.json", PL / ".claude-plugin/plugin.json"):
    json.loads(manifest.read_text(encoding="utf-8"))

for example, expected in {
    "data-analyst": {"Fabrikam Shop", "Contoso Cloud", "Lucerne", "Woodgrove", "Tailspin Apps", "Adatum"},
    "product-analyst": set(),           # New York profile: the only product role is in another city
}.items():
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp)
        shutil.copyfile(PL / f"examples/profile.{example}.yaml", ws / "profile.yaml")
        run(PL / "scripts/compile_workspace.py", "--workspace", ws)
        assert "__" not in (ws / "score_jobs.py").read_text(encoding="utf-8").replace("__name__", "").replace("__main__", "")
        if not expected:
            continue
        run(ws / "jobs.py", "--from-csv", PL / "examples/fake_jobs.csv")
        got = {r["company"]: int(r["fit_score"]) for r in rows(ws / "jobs_all.csv")}
        assert set(got) == expected, got
        assert got["Fabrikam Shop"] > got["Contoso Cloud"] > got["Tailspin Apps"], got
        assert got["Adatum"] <= 10, "deal-breaker must cap the score"
        assert got["Lucerne"] <= 45, "no JD must cap the score"
        run(PL / "scripts/log_tools.py", "--workspace", ws, "sync")
        run(PL / "scripts/log_tools.py", "--workspace", ws, "sync")
        assert len(rows(ws / "applications_log.csv")) == len(expected), "second sync must add nothing"
print("OK")
