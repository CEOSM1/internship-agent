# Guided Gmail setup

Run on first use, on `gmail`, or when a Gmail step fails. Do **one step at a time**. After each, ask with the app's question tool (`AskUserQuestion` in Claude Code; otherwise plain chat) and wait. Choices are given in brackets.

Never ask for a password or app password, never read, print or open-and-read the credentials file, and never type it for the user. If they paste a password in the chat, tell them to delete that app password and create a new one.

**0. Connector?** If you have a Gmail connector that can attach files, offer it first. [Connect it / Use an app password / I am not sure]. If it works, stop here.

**1. Python.** Run `python3 --version` (Windows: `py --version`). Below 3.9 or missing: send them to https://www.python.org/downloads/ . [Installed / I need help]

**2. 2-Step Verification.** Give https://myaccount.google.com/signinoptions/two-step-verification and say: sign in, turn it on, confirm with the phone. [It is on / I am stuck]

**3. App password.** Give https://myaccount.google.com/apppasswords and say: type the name `internship-agent`, click Create, keep the 16 letters on screen. [I have it / The page is not available]
If not available: school or work account (use a personal Gmail), 2-Step Verification not on, security keys only, or Advanced Protection.

**4. Credentials file.** Ask their system [Mac / Windows / Linux], then give these commands for them to run in their own terminal:

Mac:
```bash
mkdir -p ~/.config/internship-agent && touch ~/.config/internship-agent/credentials && chmod 600 ~/.config/internship-agent/credentials && open -e ~/.config/internship-agent/credentials
```
Linux:
```bash
mkdir -p ~/.config/internship-agent && touch ~/.config/internship-agent/credentials && chmod 600 ~/.config/internship-agent/credentials && nano ~/.config/internship-agent/credentials
```
Windows (PowerShell):
```powershell
$d="$HOME\.config\internship-agent"; mkdir $d -Force; if(!(Test-Path "$d\credentials")){ni "$d\credentials"}; notepad "$d\credentials"
```

In the editor they write two lines, with their own values, then save and close:
```
GMAIL_ADDRESS=you@gmail.com
GMAIL_APP_PASSWORD=xxxx xxxx xxxx xxxx
```
[Saved / I need help]

**5. Test.** Run `python3 SKILL_DIR/scripts/gmail.py check` (Windows: `py`). It only logs in; nothing is sent.
- `OK`: tell them Gmail is connected, and to delete the app password when their search is over.
- Missing lines: back to step 4. Login rejected: back to step 3 with a new app password. Network error: try another network, some block mail ports.
