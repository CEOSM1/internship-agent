import datetime, tempfile, unittest, zipfile
from pathlib import Path
from xml.dom import minidom

import gmail
import tracker


class TrackerTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.log = self.dir / "applications.csv"
        self.replies = self.dir / "replies.csv"
        day = lambda n: datetime.date.today() - datetime.timedelta(days=n)
        rows = [(20, "Acme", "sent"), (10, "Acme", "followup"), (9, "Beta & <Co>", "sent"),
                (1, "Gamma", "sent"), (1, "Delta", "drafted")]
        self.log.write_text("date,company,to,subject,source,status\n" + "".join(
            f"{day(n)},{c},jobs@{c[0]}.test,=1+1,https://x.test,{s}\n" for n, c, s in rows), encoding="utf-8")

    def test_kpis_and_rows(self):
        self.replies.write_text("date,company,outcome\n2026-01-01,acme,replied\n2026-01-02,Acme,interview\n")
        kpis, rows = tracker.summarize(self.log, self.replies)
        kpis = dict(kpis)
        self.assertEqual((kpis["Applications sent"], kpis["Drafts not sent"], kpis["Follow-ups sent"]), (3, 1, 1))
        self.assertEqual((kpis["Companies that answered"], kpis["Response rate (%)"], kpis["Interviews"]), (1, 33, 1))
        self.assertEqual(kpis["Follow-ups due now"], 1)  # Beta only: Acme answered, Gamma is too recent
        self.assertEqual(rows[0][:4], ["Acme", "jobs@A.test", rows[0][2], "interview"])

    def test_workbook_is_valid_and_never_runs_formulas(self):
        out = tracker.write(self.dir)
        with zipfile.ZipFile(out) as z:
            for name in z.namelist():
                minidom.parseString(z.read(name))
            sheet = z.read("xl/worksheets/sheet2.xml").decode()
        self.assertIn("Beta &amp; &lt;Co&gt;", sheet)
        self.assertNotIn("<f>", sheet)

    def test_empty_folder(self):
        kpis, rows = tracker.summarize(self.dir / "none.csv", self.replies)
        self.assertEqual((dict(kpis)["Response rate (%)"], rows), (0, []))

    def test_sync_records_replies_once_and_blocks_followup(self):
        class Client:
            def replied(self, address, since):
                return address == "jobs@B.test"
        self.assertEqual(gmail.sync(Client(), self.log), ["Beta & <Co>"])
        self.assertEqual(gmail.sync(Client(), self.log), [])
        item = {"company": "Beta & <Co>", "subject": "Re", "body": "Hi"}
        result = gmail.run([item], "followup", "me@x.test", None, self.log, 10)
        self.assertEqual(result[0][1], "skipped: they wrote back")


if __name__ == "__main__":
    unittest.main()
