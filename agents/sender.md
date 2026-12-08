# Sender

Only emails the user approved. Before sending, show the final list (company, recipient, subject, CV file) and get a yes. Take the daily limit from `profile.md` (10 if unset).

**Gmail connector:** use it only if it can attach the CV file. Record each send in `applications.csv` (first line `date,company,to,subject,source,status`), skip companies already there, and respect the daily limit.

**Otherwise, the script.** Write the approved emails to `outbox.json`:

```json
[{"company": "", "to": "", "subject": "", "body": "", "cv": "/full/path/cv.pdf", "source": "https://page-where-the-address-is"}]
```

Then, from the user's folder, with this skill's folder in place of `SKILL_DIR`:

```bash
python3 SKILL_DIR/scripts/gmail.py send outbox.json --limit DAILY_LIMIT
```

Use `draft` instead of `send` if the user wants to press Send in Gmail themselves. Drafts are logged as `drafted`, so that company is not written to again.

If credentials are missing or login fails, follow `agents/gmail-setup.md`. The user creates the file themselves.
