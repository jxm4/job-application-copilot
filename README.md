# Job Application Copilot

**An AI copilot that gets your job applications ready. You check them and click Submit.**

It's a free, open-source plugin for [Claude Code](https://code.claude.com/docs). It searches job boards, scores each job against your profile, finds the role on the
company's own site, prepares your resume and answers, and fills in the form. Then it stops.

> **Early version (0.1.0).** Job scoring, filtering and resume creation have been tested on Windows with fake data. The setup interview, live job search, browser
> form filling, Gmail drafts and the macOS/Linux scripts have **not** been tested yet. Check everything before you submit it.

**Jump to:** [What it does](#what-it-does) · [Quick start](#quick-start) · [Daily use](#daily-use) · [Resume tools](#resume-tools) ·
[Job sources](#job-sources) · [Privacy](#your-data) · [FAQ](#faq) · [Limitations](#limitations)

## What it does

| Step | The copilot | You |
|---|---|---|
| 1. Set up once | Asks for your facts, targets and resume | Answer, skip what you like |
| 2. Find jobs | Searches boards, removes duplicates, scores each job | Run one script |
| 3. Filter | Drops poor fits and tells you why | Override anything |
| 4. Prepare | Proposes a tailored resume and writes answers from your facts | Approve or reject each resume |
| 5. Fill forms | Fills every screen up to the final button | Check it and **click Submit** |

### What it never does
- Click the final Submit, or send an email. It only creates drafts.
- Enter passwords, verification codes or CAPTCHAs, sign for you, or take timed tests.
- Guess your salary, notice period, work authorisation or experience. If a fact is missing, it leaves the field blank and asks you.
- Invent experience. Your resume file is the only source of experience facts.
- Scrape or automate LinkedIn. It only opens LinkedIn links in tabs for you.

## Quick start

### 1. Get these first
| What | Needed for | Required? |
|---|---|---|
| [Claude Code](https://code.claude.com/docs) | Running the plugin | Yes |
| [Python 3.10+](https://www.python.org/downloads/) | Job search, scoring, resumes | Yes |
| Google Chrome or Microsoft Edge | Creating the resume PDF | Yes |
| Claude in Chrome extension, connected to Claude Code | Filling forms and opening tabs | Optional |
| Gmail connector in your Claude settings | Email drafts | Optional |

Without an optional item, the copilot skips the steps that need it and tells you.

### 2. Install the plugin
Type these in Claude Code, one at a time:

```
/plugin marketplace add jxm4/job-application-copilot
```
```
/plugin install job-copilot@job-application-copilot
```

### 3. Set up
```
/job-copilot:setup
```

It asks you for:
- **A folder** for your files. Use a new one, outside any code repository.
- **Your resume.** Share a PDF or DOCX, or answer questions to build one.
- **Your targets:** roles, cities, years of experience, deal-breakers.
- **Your facts:** notice period, compensation, work authorisation. Demographic questions are optional.
- **Your pitch** and one project you're proud of, in your own words.

Setup also installs the Python packages it needs inside your folder, after asking you.

## Daily use
1. **Search.** In your folder, run `jobs.bat` (Windows) or `sh jobs.sh` (macOS/Linux).
2. **Run the copilot:** `/job-copilot:run`. The first time, it suggests extra fit criteria for you to confirm.
3. **Approve** the resume changes you like.
4. **Check the open tabs** and click Submit yourself.
5. **Sites that need a login:** sign in yourself, then run `/job-copilot:phase2`.

Found a job yourself? Add its link to `manual_jobs.csv`.

**First time?** Set `jobs_per_run: 3` in `profile.yaml` and try a few jobs before you rely on it.

## Resume tools

| Command | What it does |
|---|---|
| `/job-copilot:resume import` | Reads your PDF or DOCX and shows you what it found before saving |
| `/job-copilot:resume interview` | Builds your resume by asking questions |
| `/job-copilot:resume render` | Creates a one-column DOCX and PDF with real, selectable text |
| `/job-copilot:resume variant` | Makes a version per target role, with the same facts |
| `/job-copilot:resume tailor` | Suggests changes for one job. Nothing is created until you approve |
| `/job-copilot:resume review` | Checks keywords, numbers, length and ATS safety. The score is a guide, not a real ATS result |

Before creating a file, a script checks that every employer, title, date, number and skill exists in your `resume.yaml`. It can't judge wording, so read the changes.

## Job sources
- **Job boards, through [JobSpy](https://github.com/speedyapply/JobSpy) (default).** Its README lists Indeed, ZipRecruiter, Glassdoor, SEEK / JobStreet / Jobsdb, Naukri,
  HelloWork, Bayt and BDJobs. Coverage depends on your country. LinkedIn is blocked here on purpose, and JobSpy lists Google Jobs as unavailable.
- **Your own CSV** with `title`, `company` and `job_url`. Adding `description` improves scoring.
- **Links you add** to `manual_jobs.csv`.

## Your data
Your profile, resume and logs stay in the folder you choose. Nothing is sent to this project. Information leaves your computer only when:
- Claude processes it to do the work
- you use a job site or form
- you use a connector such as Gmail

**Never post your `profile.yaml`, `resume.yaml`, `candidature.md` or logs publicly,** including in a GitHub issue.

<details>
<summary><b>What's in your folder after setup</b></summary>

```
<your folder>/
├─ profile.yaml          your facts and settings (edit this)
├─ resume.yaml           your experience, the only source of resume facts
├─ candidature.md        form answers, plus your own Q&A
├─ open_questions.md     questions waiting for you
├─ applications_log.csv  every job and its status
├─ manual_jobs.csv       job links you add
├─ jobs.bat / jobs.sh    run the job search
├─ Resumes/              your rendered resumes
└─ other scripts, templates, logs and backups
```

After editing `profile.yaml`, ask Claude to "recompile my job workspace".
</details>

## FAQ
**Will it apply to jobs for me?** No. It fills forms, and you submit them.

**Does it work for roles other than analyst?** It's designed to: roles, keywords and scoring all come from your profile. The shipped examples and tests cover analyst roles only.

**Does it cost anything?** The plugin is free. Claude Code has its own pricing and usage limits.

**It left a field blank. Is that a bug?** Usually not. It didn't have a fact it could use. Answer it in `open_questions.md`, and the next run saves your answer.

**A job board returned nothing.** Boards limit traffic and change their pages. Check `run_log.txt`, wait 30 minutes and try again.

**Can I use another AI tool?** The steps are written in a tool-neutral [WORKFLOW.md](plugins/job-copilot/WORKFLOW.md), but only Claude Code is targeted.

**How do I report a problem?** Open an issue on GitHub with what you ran and the error. Remove personal details first.

## Limitations
- The score comes from keyword matching. Use it to sort jobs, not to decide.
- The resume template's PDF text can lose a few spaces in some PDF readers. Use the DOCX where a site accepts it.
- You attach resumes to Google Forms yourself.
- By default, the next run marks every filled form as `submitted`, even if you never clicked Submit. Set `auto_submit_filled: false` in `profile.yaml` to turn this off.

## Terms of service
You are responsible for following the terms of every site you use, including the job boards read by JobSpy. LinkedIn is manual-only by design.

## More
- [CASE_STUDY.md](CASE_STUDY.md): why it's built this way
- [WORKFLOW.md](plugins/job-copilot/WORKFLOW.md): every step, status and rule
- [CHANGELOG.md](CHANGELOG.md): versions and what's untested

<details>
<summary><b>Python packages and licences</b></summary>

Setup installs these pinned packages from PyPI. They are not copied into this repo. Their own dependencies are installed by pip and are not pinned.

| Package | Version | Licence |
|---|---|---|
| python-jobspy | 1.4.1 | MIT |
| python-docx | 1.2.0 | MIT |
| pypdf | 7.2.0 | BSD-3-Clause |
| PyYAML | 6.0.4 | MIT |
| playwright | 1.65.3 | Apache-2.0 |
</details>

## Licence
[MIT](LICENSE). The fonts in the resume template have their own licence: see [NOTICE.md](NOTICE.md).
