---
name: phase2
description: Fill login-required application forms after the user has signed in to the career sites. Never submits, never enters passwords or codes.
argument-hint: "[company or ATS]"
disable-model-invocation: true
---

# Phase 2

Request: $ARGUMENTS

1. Find the workspace as in `/job-copilot:run` and run Preflight from `${CLAUDE_PLUGIN_ROOT}/WORKFLOW.md`. Browser control missing → stop and say so.
2. Ask which sites the user has signed in to. Work only on those.
3. Rows without an `answers_<slug>.json`: run `job-copilot:tailor` first, with approval for tailored resumes.
4. Start `job-copilot:fill` with the paths of `WORKFLOW.md` and the workspace, and the scope "Phase 2", or follow the *Phase 2* section here.
5. Run `log_tools.py --workspace <ws> views`, then report tabs ready for Submit and tabs waiting on the user.
