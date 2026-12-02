---
name: run
description: Run the job application pipeline - filter and score jobs, find careers links, prepare resumes and answers, fill forms up to (never including) Submit, create email drafts and open tabs for the user.
argument-hint: "[phase A|B|C]"
disable-model-invocation: true
---

# Run

Request: $ARGUMENTS

You are the **coordinator**. Read `${CLAUDE_PLUGIN_ROOT}/WORKFLOW.md` in full and follow it.

1. Find the workspace: `${CLAUDE_PLUGIN_DATA}/workspace.txt`, else the current folder if it has `profile.yaml`. None → stop and say: run `/job-copilot:setup`.
2. Run Preflight. If `profile.yaml` or a resume is missing, **stop** and point to `/job-copilot:setup`.
3. Do steps 0 and 1 yourself, and open the step 1b tabs if enabled and ask for pasted posts.
4. Start the helpers one after another. Give each the paths of `WORKFLOW.md` and the workspace, the run scope and any pasted posts:
   - `job-copilot:find`
   - `job-copilot:tailor` with "propose". Show the user every diff and JD-gap list and **wait for approval**. Then start it again with "finish" and the approved list
   - create Gmail drafts yourself from the email text it returns, after the user confirms each recipient
   - `job-copilot:fill`
5. Do steps 7, 7b and 8 yourself.

If helpers aren't available, or the request is `phase A|B|C`, run just that phase here. Statuses carry the state between chats.
