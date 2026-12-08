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


def build(item, sender):
    for key in ("company", "to", "subject", "body", "cv", "source"):
        if not str(item.get(key) or "").strip():
            raise ValueError(f"missing {key}")
    if not re.fullmatch(r"[^@\s,;<>]+@[^@\s,;<>]+\.[^@\s,;<>]+", item["to"]):
        raise ValueError("invalid recipient address")
    cv = Path(item["cv"]).expanduser()
    if cv.suffix.lower() not in CV_TYPES or not cv.is_file():
        raise ValueError("CV file not found or not a PDF/Word document")
    msg = EmailMessage(policy=policy.SMTP)
    msg["From"], msg["To"], msg["Subject"] = sender, item["to"], item["subject"]
    msg.set_content(item["body"])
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


def run(items, mode, sender, client, log, limit):
    rows, header, delimiter = read_log(log)
    today = datetime.date.today().isoformat()
    applied = {key(r["company"] or "") for r in rows}
    sent_today = sum(r["date"] == today and r.get("status") != "drafted" for r in rows)
    results = []
    for item in items:
        company = item.get("company", "?")
        if key(company) in applied:
            results.append((company, "skipped: already applied"))
            continue
        if mode == "send" and sent_today >= limit:
            results.append((company, "skipped: daily limit reached"))
            continue
        try:
            msg = build(item, sender)
            client.send(msg) if mode == "send" else client.draft(msg)
        except (ValueError, OSError, smtplib.SMTPException, imaplib.IMAP4.error) as error:
            results.append((company, f"skipped: {error}"))
            continue
        applied.add(key(company))
        status = "sent" if mode == "send" else "drafted"
        # Drafts are logged too: the user may send them by hand.
        new = not log.exists()
        with log.open("a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, header, delimiter=delimiter, extrasaction="ignore")
            if new:
                writer.writeheader()
            writer.writerow({**{k: item[k] for k in FIELDS[1:-1]}, "date": today, "status": status})
        sent_today += mode == "send"
        results.append((company, status))
    return results


def credentials(path=CREDENTIALS):
    values = {}
    if path.is_file():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            name, _, value = line.partition("=")
            values[name.strip()] = value.strip()
    address = values.get("GMAIL_ADDRESS")
    password = "".join(values.get("GMAIL_APP_PASSWORD", "").split())
    if not address or not password:
        sys.exit(f"Add GMAIL_ADDRESS= and GMAIL_APP_PASSWORD= to {path} (see README).")
    return address, password


def drafts_folder(lines):
    # The folder name is translated per account; the \Drafts flag is not.
    for line in lines:
        if rb"\Drafts" in line:
            return re.search(rb'("[^"]*"|\S+)$', line).group(1).decode()
    raise imaplib.IMAP4.error("no Drafts folder; is IMAP available on this account?")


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

    def draft(self, msg):
        with imaplib.IMAP4_SSL("imap.gmail.com", 993) as imap:
            imap.login(self.address, self.password)
            folder = drafts_folder(imap.list()[1])
            status, detail = imap.append(folder, r"(\Draft)", None, msg.as_bytes())
            if status != "OK":
                raise imaplib.IMAP4.error(str(detail))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["draft", "send"])
    parser.add_argument("outbox", type=Path)
    parser.add_argument("--limit", type=int, default=10, help="max sends per day")
    args = parser.parse_args()
    items = json.loads(args.outbox.read_text(encoding="utf-8"))
    address, password = credentials()
    results = run(items, args.mode, address, Gmail(address, password), Path("applications.csv"), args.limit)
    for company, status in results:
        print(f"{company}: {status}")
    sys.exit(any(status.startswith("skipped") for _, status in results))


if __name__ == "__main__":
    main()
