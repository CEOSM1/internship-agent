# Internship application skill: design

## Intent
A skill anyone can install from GitHub. The user connects Gmail and describes the internship they want. Agents find offers and companies, write a tailored application for each, and send the ones the user approves.

For students in any country. No AI API key: the host app is the AI.

## Goals
- Install in a few minutes in Claude Code, Codex, Antigravity and Claude.
- A copy-paste prompt for ChatGPT, Gemini, Grok and Claude chat.
- Every email is specific to the company and true to the user's CV.

## Not goals
No web app, server, database, scheduling, follow-ups, reply tracking or auto-filling of job-site forms.

## Would count as failure
- Anything sent without approval.
- An invented skill or experience in an email.
- A guessed recipient address.
- Applying to the same company twice.

## Flow
1. **Setup:** ask for criteria (role, field, location or remote, start date, duration, language), CV file, and daily limit (default 10). Save to `profile.md`.
2. **Search, two agents in parallel:**
   - Offers: current openings matching the criteria.
   - Companies: good fits for a cold application.
   Each result has a source link. A contact email is kept only if found on a published page, with that page's link.
3. **Write agent:** one short email per target, in the right language, using only facts from the CV and profile.
4. **Review:** a table (company, role, recipient, source, subject) plus each email. The user approves, edits or drops each one.
5. **Send:** approved emails only, CV attached, up to the daily limit. Each is logged to `applications.csv`.

Offers that only accept a web form are listed with their link and draft text for the user to submit.

Apps without sub-agents do the same steps in order.

## Gmail (option B)
- Use the app's Gmail connector when it can do the job, including attaching the CV.
- Otherwise `gmail.py` (Python standard library only): create drafts and send, with an app password.
- The user puts the app password in a local file themselves. The agent never asks for it, reads it out or commits it.
- The script itself refuses a duplicate company, going over the daily limit, and a missing CV.

## Approaches considered
| Option | Trade-off |
|---|---|
| A. Connector only | No code; fails where there is no connector |
| **B. Connector plus small script (chosen)** | Works in coding agents; needs 2-step verification, and some school accounts block app passwords |
| C. Google OAuth | Narrower permissions; each user needs a Google Cloud project |

Chosen: B, by the user.

## Repository (builder's call on names)
```
internship-agent/
  SKILL.md          workflow and rules
  agents/           offers.md, companies.md, writer.md, sender.md
  scripts/gmail.py  plus a small test
  CHAT_PROMPT.md    version for chat apps
  README.md         install steps per app, app password steps
  .gitignore        profile, CV, password file, log
```

Builder's calls: the name `internship-agent`, English instructions (emails follow the user's chosen language), daily limit of 10. Install paths for each app must be checked against current docs before writing the README.
