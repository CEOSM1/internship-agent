#!/usr/bin/env python3
"""Build tracker.xlsx (KPIs and applications) from applications.csv and replies.csv."""
import datetime
import re
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

import gmail

HEADER = ["Company", "Email", "Applied on", "Status", "Follow-ups", "Last contact", "Next follow-up", "Subject", "Source"]


def summarize(log, replies):
    rows = gmail.read_log(log)[0]
    # The last line for a company wins, so an interview replaces an earlier "replied".
    outcomes = {gmail.key(r["company"]): r.get("outcome") or "replied" for r in gmail.read_log(replies)[0]}
    companies = {}
    for r in rows:
        companies.setdefault(gmail.key(r["company"]), []).append(r)
    today = datetime.date.today()
    table, due, answered = [], 0, []
    for name, mine in companies.items():
        sent = [r for r in mine if r.get("status") == "sent"]
        follow_ups = sum(r.get("status") == "followup" for r in mine)
        outcome = outcomes.get(name)
        next_date = ""
        if sent and not outcome:
            try:
                gmail.followup_target(mine, mine[0]["company"])
                due += 1
                next_date = "now"
            except ValueError as why:
                if str(why) == "too soon":
                    last = max(r["date"] for r in mine)
                    next_date = str(datetime.date.fromisoformat(last) + datetime.timedelta(days=gmail.FOLLOWUP_DAYS))
        if sent and outcome:
            answered.append(outcome)
        first = (sent or mine)[0]
        status = outcome or ("waiting" if sent else "drafted")
        table.append([first["company"], first.get("to", ""), first["date"], status, follow_ups,
                      max(r["date"] for r in mine), next_date, first.get("subject", ""), first.get("source", "")])
    sent_rows = [r for r in rows if r.get("status") == "sent"]
    week = str(today - datetime.timedelta(days=6))
    kpis = [
        ("Applications sent", len(sent_rows)),
        ("Sent in the last 7 days", sum(r["date"] >= week for r in sent_rows)),
        ("Drafts not sent", sum(r[3] == "drafted" for r in table)),
        ("Follow-ups sent", sum(r.get("status") == "followup" for r in rows)),
        ("Follow-ups due now", due),
        ("Companies that answered", len(answered)),
        ("Response rate (%)", round(100 * len(answered) / len(sent_rows)) if sent_rows else 0),
        ("Interviews", sum(o in ("interview", "offer") for o in answered)),
        ("Offers", answered.count("offer")),
        ("Rejections", answered.count("rejected")),
        ("Updated", datetime.datetime.now().strftime("%Y-%m-%d %H:%M")),
    ]
    return kpis, table


def sheet(rows, widths):
    def cell(value):
        if isinstance(value, int):
            return f"<c><v>{value}</v></c>"
        # Inline strings are never evaluated as formulas.
        text = escape(re.sub(r"[^\t\n\r -퟿-�\U00010000-\U0010ffff]", "", str(value)))
        return f'<c t="inlineStr"><is><t>{text}</t></is></c>'

    cols = "".join(f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>' for i, w in enumerate(widths, 1))
    body = "".join(f"<row>{''.join(map(cell, row))}</row>" for row in rows)
    return ('<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            f"<cols>{cols}</cols><sheetData>{body}</sheetData></worksheet>")


def write(folder=Path(".")):
    kpis, table = summarize(folder / "applications.csv", folder / "replies.csv")
    package = "http://schemas.openxmlformats.org/package/2006"
    office = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    kind = "application/vnd.openxmlformats-officedocument.spreadsheetml"
    parts = {
        "[Content_Types].xml": f'<Types xmlns="{package}/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            f'<Override PartName="/xl/workbook.xml" ContentType="{kind}.sheet.main+xml"/>'
            + "".join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="{kind}.worksheet+xml"/>' for i in (1, 2))
            + "</Types>",
        "_rels/.rels": f'<Relationships xmlns="{package}/relationships">'
            f'<Relationship Id="rId1" Type="{office}/officeDocument" Target="xl/workbook.xml"/></Relationships>',
        "xl/workbook.xml": f'<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="{office}">'
            '<sheets><sheet name="KPIs" sheetId="1" r:id="rId1"/><sheet name="Applications" sheetId="2" r:id="rId2"/></sheets></workbook>',
        "xl/_rels/workbook.xml.rels": f'<Relationships xmlns="{package}/relationships">'
            + "".join(f'<Relationship Id="rId{i}" Type="{office}/worksheet" Target="worksheets/sheet{i}.xml"/>' for i in (1, 2))
            + "</Relationships>",
        "xl/worksheets/sheet1.xml": sheet([("KPI", "Value"), *kpis], [28, 18]),
        "xl/worksheets/sheet2.xml": sheet([HEADER, *table], [24, 28, 12, 12, 11, 13, 15, 40, 45]),
    }
    out = folder / "tracker.xlsx"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name, xml in parts.items():
            z.writestr(name, '<?xml version="1.0" encoding="UTF-8"?>' + xml)
    return out


if __name__ == "__main__":
    try:
        print(f"Updated {write()}")
    except PermissionError:
        sys.exit("Close tracker.xlsx in Excel, then run this again.")
