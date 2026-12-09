# internship-agent

> **New here? Read the [guide](GUIDE.md)**: 15 minutes from install to your first applications, plus a daily-use part.

An agent skill that reads your CV and cover letter, searches internships and companies, writes a tailored application for each, sends the ones **you approve** from your Gmail, and follows up when nobody answers. No AI API key: your assistant does the thinking.

## Install

**Claude Code**

```bash
git clone https://github.com/CEOSM1/internship-agent ~/.claude/skills/internship-agent
```

**Codex**

```bash
git clone https://github.com/CEOSM1/internship-agent ~/.agents/skills/internship-agent
```

**Antigravity**

```bash
git clone https://github.com/CEOSM1/internship-agent ~/.gemini/config/skills/internship-agent
```

**Claude app (claude.ai):** turn on code execution (Settings > Capabilities), zip the `internship-agent` folder, then Customize > Skills > + > Create skill > Upload a skill. There, sending needs a Gmail connector that can attach files; without one you get the texts to send yourself.

**ChatGPT, Gemini, Grok, any chat:** paste [CHAT_PROMPT.md](CHAT_PROMPT.md) and attach your CV.

Then, in an empty folder, say: *"Find me an internship."* The first time, attach your CV (and cover letter) in the chat. It then asks a few rounds of questions about the countries, positions, duration, markets and companies you want.

**Shortcuts (Claude Code):** to get `/intern-find`, `/intern-kpi` and the others:

```bash
mkdir -p ~/.claude/commands && cp ~/.claude/skills/internship-agent/commands/*.md ~/.claude/commands/
```

New here? Read the [guide](GUIDE.md).

**Automation:** type `auto` once and your assistant schedules a daily run on your computer. It checks Gmail, updates the tracker and prepares applications for you to approve with `review`. It never sends by itself, and `found` stops it for good.

## Connect Gmail

**Easiest:** say **gmail** (Claude Code: `/intern-gmail`) and your assistant guides you step by step, asking you to confirm each one.

By hand:

1. **Connector.** If your app has a Gmail connector that can attach files, connect it and stop here. Otherwise continue (Python 3.9+ needed: `python3 --version`).
2. **2-Step Verification.** Open https://myaccount.google.com/signinoptions/two-step-verification, sign in and turn it on.
3. **App password.** Open https://myaccount.google.com/apppasswords, name it `internship-agent`, click Create and keep the 16 letters on screen.
4. **Credentials file.** Create it **yourself**, never in the chat. On Mac (Linux and Windows commands are in [agents/gmail-setup.md](agents/gmail-setup.md)):

```bash
mkdir -p ~/.config/internship-agent && touch ~/.config/internship-agent/credentials && chmod 600 ~/.config/internship-agent/credentials && open -e ~/.config/internship-agent/credentials
```

   Write these two lines with your values, save and close:

```
GMAIL_ADDRESS=you@gmail.com
GMAIL_APP_PASSWORD=xxxx xxxx xxxx xxxx
```

5. **Test.** From the skill folder (this sends nothing):

```bash
python3 scripts/gmail.py check
```

An app password gives full access to your mail. Delete it in your Google account when your search is over. School and work accounts often do not offer app passwords.

## Safety

- Nothing is sent without your approval.
- Only published addresses, one application per company, 10 sends a day by default.
- Follow-ups: after 7 days, at most 2, never after a reply, and only with your approval. Say *"follow up"* whenever you like.
- Sends and drafts are logged in `applications.csv`. Delete a row only if you really want to write to that company again, for example after deleting its draft.
- You are the sender: check each email, and respect the anti-spam rules of your country and the terms of job sites.

## Test

```bash
python3 -B -m unittest discover -s scripts
```

## License

[MIT](LICENSE)
