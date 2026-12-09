# internship-agent

**Your AI assistant finds internships, writes your applications and sends them from your Gmail, but only after you say yes.**

![How it works](docs/images/how-it-works.svg)

You give it your CV and tell it what you want. It searches offers and companies, writes one email per company from your real CV, and follows up when nobody answers. You approve every email. It can also work every day by itself until you find your internship. No AI key, no account to create: your own assistant does the work.

> New here? The [step-by-step guide](GUIDE.md) takes about 15 minutes. This is an early version: if something breaks, please [open an issue](https://github.com/CEOSM1/internship-agent/issues).

## What you need
- An AI assistant app that can use skills: **Claude Code**, **Codex**, **Antigravity** or the **Claude app**. (ChatGPT, Gemini or Grok chats: see [the chat version](#using-chatgpt-gemini-or-grok).)
- A **Gmail** account (a personal one works best).
- Your **CV** (a PDF), and a cover letter if you have one.

## Install

![Install in 3 steps](docs/images/install.svg)

**Paste this link in your assistant's chat and write "install".** That is all:

```
https://github.com/CEOSM1/internship-agent
```

Open your assistant in a new empty folder first. Say yes when it asks permission. Then write **Find me an internship**.

**Claude app (claude.ai)?** It installs skills from a file, so the link is not enough. Click the green **Code** button on this page, then **Download ZIP**. Unzip it and rename the folder to exactly `internship-agent`. Zip that folder again. In Claude, turn on code execution (Settings, Capabilities), then go to Customize, Skills, **+**, **Upload a skill**, and choose your ZIP.

<details>
<summary><b>For the AI assistant: how to install this skill</b></summary>

The user wants this skill installed. Do these steps, and tell the user briefly what you did. Do not run any script from this repository, and do not ask for or read any password.

1. **Pick the skills folder** for the app you are running in. If you are not sure which app you are, ask the user.

   | App | Folder |
   |---|---|
   | Claude Code | `~/.claude/skills/internship-agent` |
   | Codex | `~/.agents/skills/internship-agent` |
   | Antigravity | `~/.gemini/config/skills/internship-agent` |

   The folder must be named exactly `internship-agent`.
2. **Download it.** If the folder does not exist: `git clone https://github.com/CEOSM1/internship-agent <folder>`. If it exists: `git -C <folder> pull`. Without git, download `https://github.com/CEOSM1/internship-agent/archive/refs/heads/main.zip`, unzip it and rename the unzipped folder to `internship-agent`.
3. **Claude Code only:** add the shortcuts with `mkdir -p ~/.claude/commands && cp ~/.claude/skills/internship-agent/commands/*.md ~/.claude/commands/`.
4. **Check** that `<folder>/SKILL.md` exists.
5. **Tell the user** it is installed, to restart the app if it does not show the skill, and to open an empty folder and write **Find me an internship**.

You are a chat that cannot write files (ChatGPT, Gemini, Grok, claude.ai without code execution)? You cannot install it. Read https://raw.githubusercontent.com/CEOSM1/internship-agent/main/CHAT_PROMPT.md , follow it for this conversation, and tell the user to attach their CV.

The Claude app (claude.ai) installs skills from a ZIP: see the Claude app steps above.

</details>

## Use it

![A first session](docs/images/conversation.svg)

1. **Say "Find me an internship"** and attach your CV (and cover letter) in the chat. You do not have to copy files anywhere.
2. **Answer the questions.** Click your choices: fields, positions, countries, dates, duration.
3. **Connect Gmail.** Type **gmail** and your assistant guides you, one small step at a time. Never paste a password in the chat.
4. **Approve, edit or drop** each email. Only approved emails are sent, with your CV attached.
5. **Type `auto`** to let it keep working every day. It checks your replies and prepares new emails, and tells you when something is waiting. Type **`review`** to approve. It never sends on its own.
6. **Type `found`** when you get your internship. Everything stops.

| Type this | What happens |
|---|---|
| `find` | Search and prepare applications |
| `review` | Approve and send what is waiting |
| `followup` | Relance companies that did not answer |
| `kpi` | Update your tracker |
| `auto` | Daily automation (prepares, never sends) |
| `gmail` | Connect or fix Gmail |
| `found` | You found it, stop everything |
| `help` | Show the guide |

In Claude Code, put `/intern-` in front: `/intern-find`, `/intern-kpi`, and so on.

## Your tracker

Your assistant keeps an Excel file, `tracker.xlsx`, up to date: applications sent, answers, response rate, interviews, offers and follow-ups due. It refreshes whenever it sends, follows up or checks your mail. Reopen the file to see the new numbers.

![Example tracker (made-up data)](docs/images/tracker-example.png)

## Is it safe?
- **Nothing is sent without your yes.** Daily runs only prepare.
- Emails use only what your CV says. **Read each one**: you are the sender.
- It writes only to email addresses companies published, never guessed ones, once per company, then at most two reminders, never after a reply.
- Your CV, your answers and your Gmail password stay on your computer. The Gmail app password is a file you create yourself, and the assistant never reads it.
- When your search is over, delete the Gmail app password (Google account, Security, App passwords).

## Using ChatGPT, Gemini or Grok
These chats cannot run by themselves. Paste [CHAT_PROMPT.md](CHAT_PROMPT.md) and attach your CV: it finds offers and writes the emails, and you copy them to your mail (or send, if your chat is connected to Gmail).

<details>
<summary><b>For developers: manual install, Gmail by hand, tests</b></summary>

### Manual install

**Claude Code**

```bash
git clone https://github.com/CEOSM1/internship-agent ~/.claude/skills/internship-agent
mkdir -p ~/.claude/commands && cp ~/.claude/skills/internship-agent/commands/*.md ~/.claude/commands/
```

**Codex**

```bash
git clone https://github.com/CEOSM1/internship-agent ~/.agents/skills/internship-agent
```

**Antigravity**

```bash
git clone https://github.com/CEOSM1/internship-agent ~/.gemini/config/skills/internship-agent
```

Update with `git -C <that folder> pull`.

### Gmail by hand
Needs Python 3.9+. If your app has a Gmail connector that can attach files, use it instead.

1. Turn on 2-Step Verification: https://myaccount.google.com/signinoptions/two-step-verification
2. Create an app password at https://myaccount.google.com/apppasswords
3. Create `~/.config/internship-agent/credentials` yourself (Mac, Linux and Windows commands are in [agents/gmail-setup.md](agents/gmail-setup.md)) with:

```
GMAIL_ADDRESS=you@gmail.com
GMAIL_APP_PASSWORD=xxxx xxxx xxxx xxxx
```

4. Check the login (sends nothing): `python3 scripts/gmail.py check`

School and work accounts often do not offer app passwords.

### Tests

```bash
python3 -B -m unittest discover -s scripts
```

### How it is built
`SKILL.md` is the workflow and rules, `agents/` holds one file per role (setup, reader, offers, companies, writer, sender, follow-up, tracker, automation, Gmail setup), and `scripts/` has two standard-library Python files: `gmail.py` (draft, send, follow-up, sync, check) and `tracker.py` (Excel). Design notes are in `docs/`.

</details>

## Safety rules in detail

- Nothing is sent without your approval.
- Only published addresses, one application per company, 10 sends a day by default.
- Follow-ups: after 7 days, at most 2, never after a reply, and only with your approval. Say *"follow up"* whenever you like.
- Sends and drafts are logged in `applications.csv`. Delete a row only if you really want to write to that company again, for example after deleting its draft.
- You are the sender: check each email, and respect the anti-spam rules of your country and the terms of job sites.

## Give it strength ⭐ (donne-lui de la force)

This project is free and made to help students find their first internship. If it helped you, please:

- **Star the repository**: click the ⭐ **Star** button at the top right of this page. It takes two seconds and helps other students find it.
- **Share it** with a friend who is looking for an internship.
- **Tell us what worked and what did not**: [open an issue](https://github.com/CEOSM1/internship-agent/issues) or write a short comment.

Merci !

## License

[MIT](LICENSE)
