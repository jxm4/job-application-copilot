---
name: setup
description: First-time setup for the job application copilot. Use when the user wants to set up, configure or edit their job profile, or when profile.yaml or resume.yaml is missing.
argument-hint: "[workspace folder]"
---

# Setup

Plugin folder: `${CLAUDE_PLUGIN_ROOT}`. Read `${CLAUDE_PLUGIN_ROOT}/WORKFLOW.md` "Rules that never bend" first.

1. **Workspace.** Ask which folder to use (any name). Never use the plugin folder. Save its absolute path in
   `${CLAUDE_PLUGIN_DATA}/workspace.txt` so later commands find it. Re-running setup edits the existing files; show a change before saving it.
2. **Environment.** Check Python 3.10+. Copy `setup_env.*` and `requirements.txt` from `${CLAUDE_PLUGIN_ROOT}/templates/workspace/` to the workspace.
   Tell the user it downloads the pinned packages, then run it on their yes.
3. **Resume.** Ask "Do you have a resume?" and follow the *import* or *interview* section of `${CLAUDE_PLUGIN_ROOT}/skills/resume/SKILL.md`.
4. **Profile.** Copy the structure of `${CLAUDE_PLUGIN_ROOT}/examples/profile.data-analyst.yaml`, never its values. Ask in small groups and save after each:
   - **Identity:** name, email, phone, LinkedIn, portfolio, GitHub, hosted resume link (optional), upload file name
   - **Targets:** role titles, search terms, track and resume variant for each; include / exclude title words; must-have and deal-breaker keywords;
     max years required; preferred, junior and too-senior title words; industries to prefer / avoid
   - **Location:** country, cities and their other spellings, remote / hybrid / onsite, relocation, address
   - **Logistics:** notice period, available from, currency, current (fixed + variable) and expected compensation, work authorisation, sponsorship
   - **Demographics:** optional. Say they can skip it; blanks are asked about, never guessed
   - **Pitch:** 3–5 lines in their own words. Tidy grammar only
   - **Flagship story:** problem, what was built, trade-offs, outcomes
   - **Answers:** self-rating rule (default 8/10, 4/5), data-processing tick boxes (default no), account creation (`ask` or `never`)
   - **Scoring:** propose skill, domain and penalty keywords with points from `resume.yaml` and the targets. The user confirms
   - **Sources:** boards for their country (README lists them). LinkedIn can't be a source
   - **LinkedIn hiring posts:** optional; keywords and profiles to open in tabs
   - **Run settings:** CSV paths, jobs per run, login-tab block, tailoring threshold, other logs, `auto_submit_filled`
5. **Never fill a blank yourself.** A required answer the user skips stays blank, and compile reports it.
6. **Compile.** Run `compile_workspace.py --workspace <folder>` from `${CLAUDE_PLUGIN_ROOT}/scripts/` with the venv Python. It puts the answers into
   `jobs.py`, `score_jobs.py` and `candidature.md`. Re-run it after every profile change.
7. **Render** the resume variants (`resume` skill, *render*).
8. **Q&A.** Offer to fill the Custom Q&A section of `candidature.md`.
9. Run `preflight.py`, show the result, and tell the user to run `jobs.bat` / `./jobs.sh` (`sh jobs.sh` if it isn't executable), then `/job-copilot:run`.
