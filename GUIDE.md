# internship-agent guide

Two parts: **[New here?](#part-1-new-here)** to get set up in about 15 minutes, and **[Every day](#part-2-every-day)** for everything else.

---

# Part 1: New here?

## What it does for you
It reads your CV and cover letter, finds internships and companies that fit, writes one tailored email per company, sends the ones **you approve** from your own Gmail, follows up when nobody answers, and keeps an Excel tracker. It can run every day by itself, but it never sends anything without your yes.

## Step 1: Install (once)
Pick your app in the [README](README.md#install). In Claude Code it is one command, plus one more for the `/` shortcuts.

## Step 2: Start
1. Create an empty folder for your search and open your assistant in it.
2. Say **"Find me an internship"** (Claude Code: `/intern-find`).
3. **Attach your CV** in the chat, and your cover letter if you have one. You do not need to copy any file yourself.
4. Answer the questions: fields and markets, positions, countries, dates, duration, pay, languages, companies you like or want to avoid.
5. Check the summary and correct anything wrong.

## Step 3: Connect Gmail
Type **gmail** (`/intern-gmail`). Your assistant guides you one step at a time: connector or app password, 2-Step Verification, the app password, the credentials file, then a test that sends nothing. Never paste a password in the chat.

## Step 4: Your first applications
You get a table of offers and companies, then each email in full. For each, answer **approve**, **edit** or **drop**. Read every email: you are the sender. Only approved emails leave, with your CV attached.

## Step 5: Let it keep going
Type **auto** and choose when. From then on, every day it checks your Gmail for replies, updates the tracker and prepares new applications and follow-ups. It **never sends by itself**. When it tells you something is waiting, type **review**.

---

# Part 2: Every day

## Shortcuts
| Claude Code | Other apps, type | What it does |
|---|---|---|
| `/intern-find` | find | Search and prepare applications |
| `/intern-review` | review | Approve and send what is waiting |
| `/intern-followup` | followup | Relance companies that have not answered |
| `/intern-kpi` | kpi | Check Gmail, update the tracker |
| `/intern-auto` | auto / auto off | Turn the daily automation on or off |
| `/intern-setup` | setup | Change criteria or documents |
| `/intern-gmail` | gmail | Connect or fix Gmail |
| `/intern-found` | found | You found your internship: stops everything |
| `/intern-help` | help | Show this guide |

Add details after any shortcut: `/intern-find only Berlin, fintech`. You can also just write what you want in your own words, in your own language.

## A good routine
- **Each morning:** `review`. Approve the good ones, drop the rest.
- **Friday:** open `tracker.xlsx` (or type `kpi`). Few answers after 20 applications? Use `setup` to widen your criteria, or improve your CV.
- **After a phone call or interview:** tell your assistant, so the tracker counts it and follow-ups stop.

## Your tracker
`tracker.xlsx` shows applications sent, answers, response rate, interviews, offers and follow-ups due, with one line per company. It refreshes after every send, every follow-up, every daily run and every `kpi`. It does not update by itself while closed, so reopen it to see new numbers. Close it before a run if Excel complains it is locked. Do not edit it by hand: it is rebuilt each time.

## Rules you can count on
- Nothing is sent without your yes. The daily automation only prepares.
- Emails use only facts from your CV and answers. Check them anyway.
- Only email addresses the company published, never guessed ones.
- One application per company, then at most 2 follow-ups, never after an answer.
- 10 sends a day by default. Ask for another limit in `setup`.
- Every answer from a company, even an automatic acknowledgement, stops follow-ups to it.

## When you find your internship
Type **found**. It stops the automation for good, updates the tracker and reminds you to delete the Gmail app password (Google account, Security, App passwords).

## Problems
| Problem | Fix |
|---|---|
| `/intern-...` does not appear | Run the shortcut copy command from the README, then restart your app. |
| "Gmail connection failed" | Type `gmail`. Most often a typo in the app password: create a new one. |
| No app passwords page | 2-Step Verification is off, or this is a school or work account. Use a personal Gmail. |
| Automation did not run | The computer must be on and the app open. Type `daily` to run it now, or `auto` to set it up again. |
| An email to a company bounced | Delete its line from `applications.csv` only if you want to write again. Tell your assistant the address was wrong. |
| It wants to write to a company twice | Safety rule working. To allow it, delete that company's line in `applications.csv`. |
| Update the skill | `git -C ~/.claude/skills/internship-agent pull` (path differs in other apps), then run the shortcut copy command again. |

## Give it strength
If this helped you, star the repository on GitHub (the ⭐ button) and tell a friend. It is free and made for students like you.

## Your data
Everything stays on your computer: your CV, `profile.md`, `applications.csv`, `tracker.xlsx` and the Gmail password file. The repository ignores all of them. Your assistant's provider sees what you write in the chat and the pages it reads, as usual.
