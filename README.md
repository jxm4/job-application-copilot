# Job Application Copilot

An AI job-application copilot with human approval gates, packaged as a Claude Code plugin. It finds and scores jobs, finds each role on the company's own site,
prepares a resume and truthful answers, fills the form, and stops. **You** check it and click Submit.

## What it isn't
- Not an auto-apply bot. It never clicks the final Submit and never sends an email.
- It never enters passwords, verification codes or CAPTCHAs, never signs for you and never takes timed tests.
- It doesn't guess. A missing fact is left blank, asked, and saved for next time.
- It doesn't scrape or automate LinkedIn. It only opens LinkedIn links in tabs for you.

## Install
You need:

| Dependency | Used for | How to get it |
|---|---|---|
| Claude Code | Running the plugin | https://code.claude.com/docs |
| Python 3.10+ | Search, scoring, resumes | https://www.python.org/downloads/ |
| Google Chrome or Edge | PDF rendering | Already on most machines, or `python -m playwright install chromium` in the venv |
| Claude in Chrome extension | Form filling and tabs (optional) | Install the extension and connect it to Claude Code |
| Gmail connector | Email drafts (optional) | Connect Gmail in your Claude settings |

Setup installs these pinned Python packages into a venv in your workspace. They are not copied into this repo.

| Package | Version | Licence |
|---|---|---|
| python-jobspy | 1.4.1 | MIT |
| python-docx | 1.2.0 | MIT |
| pypdf | 7.2.0 | BSD-3-Clause |
| PyYAML | 6.0.4 | MIT |
| playwright | 1.65.3 | Apache-2.0 |

Their own dependencies (pandas and others) are installed by pip and are not pinned.

From a local copy of this repo, inside Claude Code:

```
/plugin marketplace add ./job-application-copilot
/plugin install job-copilot@job-application-copilot
```

Once the repo is on GitHub, use `/plugin marketplace add <owner>/<repo>` instead.

## Set up
Run `/job-copilot:setup`. It asks for a folder of your choice, imports your resume (PDF or DOCX) or interviews you to build one, asks for your targets, location,
compensation and other facts, then fills them into the scripts. After editing `profile.yaml`, ask Claude to recompile, or run `compile_workspace.py` yourself.

Your folder ends up like this:

```
<your folder>/
├─ profile.yaml  resume.yaml  candidature.md  open_questions.md  ats_playbook.md
├─ setup_env.bat/.sh  jobs.bat/.sh  jobs.py  score_jobs.py  requirements.txt
├─ resume_template.html  resume_base.json
├─ jobs_all.csv  manual_jobs.csv  applications_log.csv  run_log.txt
├─ output/  handoff/  backups/
└─ Resumes/{Master, Custom Resume, Google forms, LinkedIn Easy Apply}/
```

## Use
1. Run `jobs.bat` (Windows) or `sh jobs.sh` (macOS/Linux) to search. Add `auto` for unattended runs.
2. Run `/job-copilot:run`. The first run proposes fit criteria for you to confirm.
3. Approve or reject each tailored resume.
4. Check the open tabs and click Submit yourself.
5. Sign in to career sites that need it, then run `/job-copilot:phase2`.

Statuses, caps and stop points are in [WORKFLOW.md](plugins/job-copilot/WORKFLOW.md).

## Resume
`resume.yaml` is the single source of truth for experience.

- `/job-copilot:resume import` or `interview`: build `resume.yaml`
- `/job-copilot:resume render`: DOCX and PDF, single column, real text, standard headings, one template
- `/job-copilot:resume variant`: one version per target role, same facts
- `/job-copilot:resume tailor`: per-job changes, rendered only after you approve the diff
- `/job-copilot:resume review`: keyword coverage, quantified bullets, length and ATS safety. The score is a heuristic, not a real ATS result

Before rendering, a script checks that every employer, title, date, number and skill exists in `resume.yaml`. It can't judge wording, so read the diff.

## Job sources
Set `sources:` in `profile.yaml`.

- **`jobspy`** (default): JobSpy's README lists Indeed, ZipRecruiter, Glassdoor, SEEK / JobStreet / Jobsdb, Naukri, HelloWork, Bayt and BDJobs. Coverage depends on your
  country. LinkedIn is blocked here on purpose, and Google Jobs is listed by JobSpy as unavailable.
- **`csv`**: a file you exported yourself, with `title`, `company` and `job_url` (`description` improves scoring).
- **Manual links**: add rows to `manual_jobs.csv`.

To add a source, write a `source_<type>` function in `jobs.py.tmpl`.

## Limitations
- Full automation targets Claude Code. Other agents can follow WORKFLOW.md, but that is untested.
- The browser steps, Gmail drafts and the macOS/Linux scripts have not been tested in 0.1.0. See [CHANGELOG.md](CHANGELOG.md).
- Boards rate-limit and change their pages. A failed source is reported in `run_log.txt`.
- The scorer matches keywords. Treat it as a sort order, not a verdict.
- With `auto_submit_filled: true`, the next run marks filled forms as submitted even if you never clicked Submit. Set it to `false` if you track response rates.
- Google Forms resume uploads are always done by you.

## Your data
Everything stays in your folder, except what you send to Claude, to job sites and to your connectors. `.gitignore` covers personal files, but it's safer to keep your
workspace outside this repo.

## Terms of service
You are responsible for following the terms of every site you use, including job boards read by JobSpy. LinkedIn is manual-only by design.

## Licence
MIT. Fonts embedded in the resume template have their own licence: see [NOTICE.md](NOTICE.md).
