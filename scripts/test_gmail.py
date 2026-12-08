import datetime, email, smtplib, tempfile, unicodedata, unittest
from email import policy
from pathlib import Path
from unittest import mock

import gmail


class Fake:
    def __init__(self, fail=False):
        self.sent, self.drafts, self.fail = [], [], fail

    def send(self, msg):
        if self.fail:
            raise OSError("smtp down")
        self.sent.append(msg)

    def draft(self, msg):
        self.drafts.append(msg)


class GmailTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.cv = self.dir / "CV_Éloïse.pdf"
        self.cv.write_bytes(b"%PDF-1.4")
        self.log = self.dir / "applications.csv"

    def item(self, company="Acme", **kw):
        return {"company": company, "to": "jobs@acme.test", "subject": "Internship",
                "body": "Étudiant à Zürich", "cv": str(self.cv), "source": "https://acme.test", **kw}

    def run_(self, items, mode="send", limit=10, client=None):
        return [s for _, s in gmail.run(items, mode, "me@x.test", client or Fake(), self.log, limit)]

    def test_duplicate_company(self):
        self.assertEqual(self.run_([self.item("Acme"), self.item(" acme ")]),
                         ["sent", "skipped: already applied"])

    def test_logged_company_skipped(self):
        self.run_([self.item()])
        self.assertEqual(self.run_([self.item("ACME")]), ["skipped: already applied"])

    def test_daily_limit(self):
        self.assertEqual(self.run_([self.item("A"), self.item("B")], limit=1),
                         ["sent", "skipped: daily limit reached"])
        self.assertEqual(self.run_([self.item("C")], limit=1), ["skipped: daily limit reached"])

    def test_bad_item_does_not_block(self):
        got = self.run_([self.item("A", cv="nope.pdf"), self.item("B")])
        self.assertTrue(got[0].startswith("skipped:"))
        self.assertEqual(got[1], "sent")

    def test_bad_input_rejected(self):
        secret = self.dir / "credentials"
        secret.write_text("x")
        for bad in ({"to": "a@x.test, b@y.test"}, {"to": "no-at"}, {"to": "a@x.test\nBcc: z@y.test"},
                    {"subject": ""}, {"cv": str(secret)}):
            with self.assertRaises(ValueError, msg=bad):
                gmail.build(self.item(**bad), "me@x.test")

    def test_send_failure_not_logged(self):
        self.assertTrue(self.run_([self.item()], client=Fake(fail=True))[0].startswith("skipped:"))
        self.assertFalse(self.log.exists())

    def test_draft_is_logged_and_blocks_a_second_application(self):
        client = Fake()
        self.assertEqual(self.run_([self.item()], mode="draft", client=client), ["drafted"])
        self.assertEqual((len(client.drafts), client.sent), (1, []))
        self.assertEqual(self.run_([self.item()]), ["skipped: already applied"])
        self.assertEqual(self.run_([self.item("B")], limit=1), ["sent"])

    def test_log_saved_by_excel(self):
        today = datetime.date.today().isoformat()
        self.log.write_text(f"date;company;to;subject;source;status\n{today};Acme;a@a.test;s;u;sent\n",
                            encoding="utf-8-sig")
        self.assertEqual(self.run_([self.item(), self.item("B")]), ["skipped: already applied", "sent"])
        self.assertEqual(self.run_([self.item("B")]), ["skipped: already applied"])

    def test_unreadable_log_stops_before_sending(self):
        client = Fake()
        for content in ("Société;x\n".encode("cp1252"), b"foo,bar\n1,2\n"):
            self.log.write_bytes(content)
            with self.assertRaises(SystemExit):
                self.run_([self.item()], client=client)
        self.assertEqual(client.sent, [])

    def test_unicode_forms_are_one_company(self):
        names = [unicodedata.normalize(form, "Société") for form in ("NFC", "NFD")]
        self.assertEqual(self.run_([self.item(n) for n in names]), ["sent", "skipped: already applied"])

    def test_quit_failure_after_delivery_counts_as_sent(self):
        with mock.patch("smtplib.SMTP_SSL") as smtp:
            smtp.return_value.quit.side_effect = smtplib.SMTPResponseException(451, "bye")
            gmail.Gmail("me@x.test", "pw").send("msg")
            smtp.return_value.send_message.assert_called_once_with("msg")

    def test_unicode(self):
        raw = gmail.build(self.item(), "me@x.test").as_bytes()
        msg = email.message_from_bytes(raw, policy=policy.default)
        self.assertIn("Étudiant à Zürich", msg.get_body().get_content())
        self.assertEqual(next(msg.iter_attachments()).get_filename(), "CV_Éloïse.pdf")

    def test_password_spaces(self):
        f = self.dir / "credentials"
        f.write_text("GMAIL_ADDRESS=me@x.test\nGMAIL_APP_PASSWORD=abcd efgh ijkl mnop\n")
        self.assertEqual(gmail.credentials(f), ("me@x.test", "abcdefghijklmnop"))

    def test_drafts_folder_is_found_by_flag(self):
        lines = [b'(\\HasNoChildren) "/" "INBOX"', b'(\\Drafts \\HasNoChildren) "/" "[Gmail]/Brouillons"']
        self.assertEqual(gmail.drafts_folder(lines), '"[Gmail]/Brouillons"')


if __name__ == "__main__":
    unittest.main()
