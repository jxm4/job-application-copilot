# ATS Playbook: how each site's forms behave

Read the section for a site **before** filling it. Add a line when you find a new quirk. This file says *how* to enter values; the values come from
`candidature.md`, `profile.yaml` and `resume.yaml`. Never write personal data, salaries or the companies you applied to here.

## General
- The first click in a background tab is often swallowed. Check the value after clicking.
- Values set by JS often don't stick on React forms. Prefer real typing, then read the value back before Save / Next.
- Never click the final Submit / Apply. Do click Save / Next / Continue between pages, and fix red errors first.
- Success pages: URL contains `applythankyou?status=success`, `/success/`, `jobTasks/completed`, `post-apply`, `/job/applied`, `applySuccess=true` or
  `/alreadyresponded`, or the page says "Thank you for applying". `status=alreadyApplied` = applied earlier.
- Number-only fields strip text: use plain digits. Leave honeypot fields empty.

## Workday (`*.myworkdayjobs.com`, `*.myworkdaysite.com`)
- Pages: (Autofill with Resume) → My Information → My Experience → Application Questions → Voluntary Disclosures → Review. Progress: `[data-automation-id=progressBarActiveStep]`.
- Autofill: upload, wait about 4 s, Continue. The parser can leave Company blank, get titles wrong or miss a job. Fix against `resume.yaml`.
- Role Description and Job Location can be required on every work row. "Add Another" appends the new row last.
- Text: real keystrokes. After a JS set on a textarea, click in and press `ctrl+End space BackSpace`.
- Dropdowns (`button[aria-haspopup=listbox]`): open with a real click, then click the option by exact text.
- "How did you hear": a dropdown, or a search prompt (type, Enter, click `[data-automation-id=promptOption]`).
- Radios: JS `.click()` on the input works; verify `.checked`. "I currently work here": click the label.
- Phone: national number only, no country code. Dates: click the month segment, then type MMYYYY.
- School not listed: use "Other" only if the form's own hint says so; flag it.

## Greenhouse
- react-select: click the combobox, read the visible `[role=listbox]` options, click one. A hidden phone-country listbox can always be in the DOM: filter it out.
- Embedded on a company site: open `job-boards.greenhouse.io/embed/job_app?for=<board>&token=<job id>`. Check the location there; it can differ from the listing.

## Lever
- Plain inputs: JS value + input/change events. Radios by `value`. Custom cards: find each by its `[baseTemplate]` JSON `text`. Current location is a typeahead.

## Ashby
- Yes/No are buttons or labels inside `[class*=fieldEntry]`. Typeaheads need typing, then picking the suggestion.
- Salary and "how did you hear" can be typeahead selects: clear the box to list `[role=option]` buckets, then mousedown + click.

## Phenom
- Steps in the URL `step=1..4`. Upload the resume on the experience step; the step 1 parser can freeze the tab.
- Selects: use a form-input tool; JS setters don't stick. The email field can clear itself: retype before Next.
- Next can carry a "by clicking you consent" line: fill the step and leave Next to the user.

## Oracle HCM (`*.oraclecloud.com/hcmUI/CandidateExperience`)
- Apply Now → email + terms checkbox (leave the checkbox to the user) → form. Leave `honeypot` empty.
- Use "Upload Resume", not "Import your profile". A saved profile can hold an old resume: replace it, and flag stale work history.

## iCIMS (`*.icims.com`)
- The form is in `#icims_content_iframe` (same origin). The zip field can be limited to 5 characters: if the postal code doesn't fit, leave it blank and flag.

## Darwinbox (`*.darwinbox.in`)
- Pill steps ending in Submit. Fields aren't reachable by JS: click by coordinate, type, look again (error banners shift the layout). Red-dot pills = errors.

## Keka (`*.keka.com/careers`)
- Upload to the **second** file input. Country code: `select[name="mobilePhone.countryCode"]`. It can come back blank after parsing.
- Dates are month pickers or jQuery UI pickers: set year and month, then click the day. Often ends in a CAPTCHA.

## Kula (`careers.kula.ai`)
- "Application form" tab (`/apply/?tab=application`). Use the lower `Resume *` input. Phone needs real typing; address is a typeahead.

## Eightfold (`/careers/apply`)
- Resume upload can open a Data Privacy Agreement: leave Confirm to the user unless acknowledgements are approved for this run.
- Dropdowns are typeaheads. Choosing a country reveals more fields.

## Avature (register-to-apply)
- One long plain form; JS value + events stick. State loads about 2 s after Country. "Add another" needs a real click. Password and privacy box are the user's.

## ADP Workforce Now
- Consent and the one-time code are the user's. Custom dropdowns: click, then click the option by position. The e-signature and Submit are the user's.

## Google Careers
- Steps: profile → role information → voluntary self-identification → review. Self-ID has hidden duplicate inputs: use coordinate clicks. Answers don't carry over between jobs.

## Amazon Jobs
- Most sections carry over from the saved profile: flag anything that differs from `profile.yaml`. Work-eligibility radios are hidden inputs.

## Google Forms
- Text: native value setter + input/change. Radios: `.click()` on `[role=radio][data-value]`, then read `aria-checked`. Leaving the tab loses the draft.
- File upload opens the Drive picker, which can't be automated: the user attaches the resume.

## LinkedIn
- Manual-only. Open the link in a tab and stop.
