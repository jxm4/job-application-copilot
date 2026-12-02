# Case study: a job-application copilot with approval gates

## Problem
Applying well is slow. A good application means finding the role on the company's own site, checking fit, adjusting a resume, and retyping the same facts into a
different form each time. Auto-apply bots remove the effort but also the judgement: they guess answers, send weak applications and act in the user's name unseen.

**User:** an experienced job seeker applying to many roles, who wants speed without losing control of what is said about them.

**Job to be done:** "Get me to a correct, ready-to-submit application, and only ask me what only I can answer."

## Starting point
It began as a personal pipeline for one role family in one city, with one person's facts written into scripts and prompts. It worked for that person and nobody else.
The product question was which parts are the *method* and which parts are the *user*.

## Decisions

| Decision | Why | Trade-off |
|---|---|---|
| Setup captures facts; the model makes judgement calls | Facts must be exact and stable. Fit and wording need context | A longer setup |
| Stop before Submit, always | Submission is irreversible and in the user's name | The user still has to click |
| Missing fact → blank, ask, save | A wrong salary or visa answer costs more than a blank | Early runs ask more |
| One source of experience facts (`resume.yaml`) | Forms, emails and resumes can't contradict each other | Another file to maintain |
| Approve each tailored resume from a diff | Tailoring is where exaggeration creeps in | Slower than silent tailoring |
| Script-checked numbers, dates, employers and skills | A check is more reliable than asking a model to be careful | Wording still needs a human |
| LinkedIn is manual-only | Respects the platform and protects the user's account | Fewer jobs found automatically |
| Inferred criteria need confirmation | Filtering stays consistent between runs | One extra review |
| Compile the profile into plain scripts | Users can run and read the search without an agent | Must recompile after edits |
| Three helpers with handoff files | Finding, writing and filling need different tools and models | More files; state lives in statuses |

## What was cut
- Auto-submit and auto-send
- LinkedIn scraping
- Rating skills the resume doesn't evidence
- Shrinking fonts to fit one page. The tool proposes bullets to cut instead

## Success metrics
No results are claimed yet. These are the measures to track.

| Metric | Definition | Watch out for |
|---|---|---|
| Time per application | Minutes of user time from job found to Submit | Includes answering questions and reviewing diffs |
| Response rate | Applications with a human reply ÷ submitted | `auto_submit_filled` can inflate the denominator |
| Interview conversion | First interviews ÷ submitted | Small samples: compare over months |
| **Guardrail:** corrections | Answers the user changes before Submit | Should fall over time |
| **Guardrail:** repeat questions | Questions asked twice | Should be near zero |

## Next
- Measure the metrics above with real users
- More resume templates
- Tested support for other agents and for macOS/Linux
