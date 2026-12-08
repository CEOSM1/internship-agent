#!/usr/bin/env python3
"""Draft or send internship applications through Gmail with an app password."""
import argparse
import csv
import datetime
import imaplib
import json
import mimetypes
import re
import smtplib
import sys
import unicodedata
from email import policy
from email.message import EmailMessage
from pathlib import Path

CREDENTIALS = Path.home() / ".config" / "internship-agent" / "credentials"
FIELDS = ["date", "company", "to", "subject", "source", "status"]
# Only CV formats can be attached, so a manipulated outbox cannot mail out other files.
CV_TYPES = {".pdf", ".doc", ".docx", ".odt"}
FOLLOWUP_DAYS, MAX_FOLLOWUPS = 7, 2
SHARED_DOMAINS = {"gmail.com", "outlook.com", "hotmail.com", "yahoo.com", "icloud.com", "orange.fr", "free.fr"}


def build(item, sender, attach=True):
    for key in ("company", "to", "subject", "body", "source") + (("cv",) if attach else ()):
        if not str(item.get(key) or "").strip():
            raise ValueError(f"missing {key}")
    if not re.fullmatch(r"[^@\s,;<>]+@[^@\s,;<>]+\.[^@\s,;<>]+", item["to"]):
        raise ValueError("invalid recipient address")
    msg = EmailMessage(policy=policy.SMTP)
    msg["From"], msg["To"], msg["Subject"] = sender, item["to"], item["subject"]
    msg.set_content(item["body"])
    if not attach:
        return msg
    cv = Path(item["cv"]).expanduser()
    if cv.suffix.lower() not in CV_TYPES or not cv.is_file():
        raise ValueError("CV file not found or not a PDF/Word document")
    maintype, subtype = (mimetypes.guess_type(cv.name)[0] or "application/octet-stream").split("/")
    msg.add_attachment(cv.read_bytes(), maintype=maintype, subtype=subtype, filename=cv.name)
    return msg


def key(company):
    return " ".join(unicodedata.normalize("NFKC", str(company)).split()).casefold()


def read_log(log):
    """Return the logged rows and the file's header and delimiter (Excel may change it)."""
    if not log.exists():
        return [], FIELDS, ","
    try:
        lines = log.read_text(encoding="utf-8-sig").splitlines()
    except UnicodeDecodeError:
        sys.exit(f"{log} is not UTF-8. Save it again as CSV UTF-8, then retry.")
    delimiter = ";" if lines and ";" in lines[0] else ","
    reader = csv.DictReader(lines, delimiter=delimiter)
    header = reader.fieldnames or []
    if not {"date", "company"} <= set(header):
        sys.exit(f"{log} needs this first line: {','.join(FIELDS)}")
    return list(reader), header, delimiter


def followup_target(rows, company):
    """Return the original application row, or raise ValueError if no follow-up is due."""
    mine = [r for r in rows if key(r["company"] or "") == key(company)]
    sent = [r for r in mine if r.get("status") == "sent"]
    if not sent:
        raise ValueError("never sent")
    follow_ups = [r for r in mine if r.get("status") == "followup"]
    if len(follow_ups) >= MAX_FOLLOWUPS:
        raise ValueError("already followed up twice")
    last = max(datetime.date.fromisoformat(r["date"]) for r in sent + follow_ups)
    if (datetime.date.today() - last).days < FOLLOWUP_DAYS:
        raise ValueError("too soon")
    return sent[0]


def reply_from(address):
    # A colleague may answer, so match the company's domain; shared providers need the full address.
    domain = address.rsplit("@", 1)[-1].lower()
    return address if domain in SHARED_DOMAINS else "@" + domain


def sync(client, log):
    """Record in replies.csv the companies that wrote back; return the new ones."""
    replies = log.with_name("replies.csv")
    known = {key(r["company"]) for r in read_log(replies)[0]}
    new = []
    for row in read_log(log)[0]:
        name = key(row["company"])
        if row.get("status") != "sent" or name in known:
            continue
        if client.replied(row["to"], datetime.date.fromisoformat(row["date"])):
            fresh = not replies.exists()
            _, header, delimiter = read_log(replies) if not fresh else (None, ["date", "company", "outcome"], ",")
            with replies.open("a", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, header, delimiter=delimiter, extrasaction="ignore")
                if fresh:
                    writer.writeheader()
                writer.writerow({"date": datetime.date.today().isoformat(), "company": row["company"], "outcome": "replied"})
            known.add(name)
            new.append(row["company"])
    return new


def run(items, mode, sender, client, log, limit):
    rows, header, delimiter = read_log(log)
    today = datetime.date.today().isoformat()
    applied = {key(r["company"] or "") for r in rows}
    sent_today = sum(r["date"] == today and r.get("status") != "drafted" for r in rows)
    answered = {key(r["company"]) for r in read_log(log.with_name("replies.csv"))[0]}
    results = []
    for item in items:
        company = item.get("company", "?")
        if mode != "followup" and key(company) in applied:
            results.append((company, "skipped: already applied"))
            continue
        if mode != "draft" and sent_today >= limit:
            results.append((company, "skipped: daily limit reached"))
            continue
        try:
            if mode == "followup":
                first = followup_target(rows, company)
                if key(company) in answered:
                    raise ValueError("they wrote back")
                # Recipient comes from the log, never from the outbox.
                item = {**item, "company": first["company"], "to": first["to"], "source": first["source"]}
                if client.replied(first["to"], datetime.date.fromisoformat(first["date"])):
                    raise ValueError("they wrote back")
            msg = build(item, sender, attach=mode != "followup")
            client.draft(msg) if mode == "draft" else client.send(msg)
        except (ValueError, OSError, smtplib.SMTPException, imaplib.IMAP4.error) as error:
            results.append((company, f"skipped: {error}"))
            continue
        applied.add(key(company))
        status = {"send": "sent", "draft": "drafted", "followup": "followup"}[mode]
        # Drafts are logged too: the user may send them by hand.
        new = not log.exists()
        with log.open("a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, header, delimiter=delimiter, extrasaction="ignore")
            if new:
                writer.writeheader()
            row = {**{k: item[k] for k in FIELDS[1:-1]}, "date": today, "status": status}
            writer.writerow(row)
        rows.append(row)
        sent_today += mode != "draft"
        results.append((company, "followed up" if mode == "followup" else status))
    return results


def credentials(path=CREDENTIALS):
    values = {}
    if path.is_file():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            name, _, value = line.partition("=")
            values[name.strip()] = value.strip().strip("\"'")
    address = values.get("GMAIL_ADDRESS")
    password = "".join(values.get("GMAIL_APP_PASSWORD", "").split())
    if not address or not password:
        sys.exit(f"Add GMAIL_ADDRESS= and GMAIL_APP_PASSWORD= to {path} (see README).")
    return address, password


def special_folder(lines, flag):
    # Folder names are translated per account; flags such as \Drafts are not.
    for line in lines:
        if flag in line:
            return re.search(rb'("[^"]*"|\S+)$', line).group(1).decode()
    raise imaplib.IMAP4.error(f"no {flag.decode()} folder; is IMAP available on this account?")


class Gmail:
    def __init__(self, address, password):
        self.address, self.password = address, password

    def send(self, msg):
        smtp = smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=60)
        try:
            smtp.login(self.address, self.password)
            smtp.send_message(msg)
        except BaseException:
            smtp.close()
            raise
        try:
            smtp.quit()
        except (OSError, smtplib.SMTPException):
            smtp.close()  # already delivered: a failed goodbye must not cause a resend

    def check(self):
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=60) as smtp:
            smtp.login(self.address, self.password)
        with imaplib.IMAP4_SSL("imap.gmail.com", 993) as imap:
            imap.login(self.address, self.password)

    def replied(self, address, since):
        # shortcut: bounces come from mailer-daemon and are not detected; parse them if it matters.
        with imaplib.IMAP4_SSL("imap.gmail.com", 993) as imap:
            imap.login(self.address, self.password)
            folder = special_folder(imap.list()[1], rb"\All")
            if imap.select(folder, readonly=True)[0] != "OK":
                raise imaplib.IMAP4.error("cannot check replies")
            month = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[since.month - 1]
            status, data = imap.search(None, "FROM", f'"{reply_from(address)}"', "SINCE", f"{since.day}-{month}-{since.year}")
            if status != "OK":
                raise imaplib.IMAP4.error("cannot check replies")
            return bool(data[0].split())

    def draft(self, msg):
        with imaplib.IMAP4_SSL("imap.gmail.com", 993) as imap:
            imap.login(self.address, self.password)
            folder = special_folder(imap.list()[1], rb"\Drafts")
            status, detail = imap.append(folder, r"(\Draft)", None, msg.as_bytes())
            if status != "OK":
                raise imaplib.IMAP4.error(str(detail))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["draft", "send", "followup", "sync", "check"])
    parser.add_argument("outbox", type=Path, nargs="?", help="not needed for sync or check")
    parser.add_argument("--limit", type=int, default=10, help="max sends per day")
    args = parser.parse_args()
    if args.mode not in ("sync", "check") and not args.outbox:
        parser.error("outbox file required")
    address, password = credentials()
    client, log = Gmail(address, password), Path("applications.csv")
    if args.mode == "check":
        try:
            client.check()
        except (OSError, smtplib.SMTPException, imaplib.IMAP4.error) as error:
            sys.exit(f"Gmail connection failed: {error}")
        print(f"Gmail connection OK for {address}. Nothing was sent.")
        return
    if args.mode == "sync":
        results = [(company, "wrote back") for company in sync(client, log)]
        print(f"{len(results)} new replies")
    else:
        items = json.loads(args.outbox.read_text(encoding="utf-8"))
        results = run(items, args.mode, address, client, log, args.limit)
    for company, status in results:
        print(f"{company}: {status}")
    import tracker  # here to avoid a circular import
    try:
        tracker.write()
    except PermissionError:
        print("tracker.xlsx is open: close it and run tracker.py")
    sys.exit(any(status.startswith("skipped") for _, status in results))


if __name__ == "__main__":
    main()
