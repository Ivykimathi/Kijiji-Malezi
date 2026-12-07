import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException

from app import database
from app.modules.accounts import service as accounts
from app.modules.mamawell import service as well


class MamaWellTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.sqlite3"
        self.path_patcher = patch.object(database, "DB_PATH", self.db_path)
        self.path_patcher.start()
        database.init_db()

    def tearDown(self):
        self.path_patcher.stop()
        self.temp_dir.cleanup()

    def test_checkins_stay_with_their_owner_and_experts_start_unverified(self):
        amina = accounts.register("Amina", "amina.well@malezi.test", "welcome123", "Pregnancy", "")["user"]
        njeri = accounts.register("Njeri", "njeri.well@malezi.test", "welcome123", "Newborn", "")["user"]
        well.add_checkin(amina, "Heavy", "A long afternoon.", date.today().isoformat())

        self.assertEqual(len(well.list_checkins(amina)["entries"]), 1)
        self.assertEqual(well.list_checkins(njeri)["entries"], [])
        public = well.list_sessions()
        self.assertTrue(public)
        self.assertTrue(all(item["credential_label"] == "Credentials not verified" for item in public))
        self.assertNotIn("long afternoon", str(public).lower())

        with self.assertRaises(HTTPException) as blocked_verify:
            well.verify_session(njeri, public[0]["id"])
        self.assertEqual(blocked_verify.exception.status_code, 403)

        care = accounts.login("care@malezi.test", "village-care")["user"]
        verified = well.verify_session(care, public[0]["id"])
        self.assertEqual(verified["credential_label"], "Verified expert")
        self.assertTrue(care["is_moderator"])

        question = well.ask_question(amina, public[0]["id"], "What should I write down before the visit?")
        with self.assertRaises(HTTPException) as blocked:
            well.reply_to_question(njeri, question["id"], "I would ask about feeding.")
        self.assertEqual(blocked.exception.status_code, 403)
        reply = well.reply_to_question(care, question["id"], "Write the questions you do not want to forget.")
        self.assertTrue(reply["from_host"])

    def test_one_checkin_per_day_and_stories_leave_checkins_private(self):
        amina = accounts.register("Amina", "amina.story@malezi.test", "welcome123", "Pregnancy", "")["user"]
        njeri = accounts.register("Njeri", "njeri.story@malezi.test", "welcome123", "Newborn", "")["user"]
        day = date.today().isoformat()
        well.add_checkin(amina, "Tired", "A long afternoon.", day)
        updated = well.add_checkin(amina, "Hopeful", "A quieter evening.", day)
        entries = well.list_checkins(amina)["entries"]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["id"], updated["id"])
        self.assertEqual(entries[0]["mood"], "Hopeful")

        story = well.add_story(amina, "After clinic", "I wrote the questions down before I left.")
        reply = well.reply_to_story(njeri, story["id"], "That paper helped me too.")
        self.assertEqual(reply["author_role"], "mother")
        public = well.list_stories()
        blob = str(public).lower()
        self.assertIn("after clinic", blob)
        self.assertNotIn("quieter evening", blob)
        self.assertNotIn("quieter evening", str(well.list_sessions()).lower())
        self.assertTrue(all(
            reply["author_role"] == "mother"
            for story in public
            for reply in story["replies"]
        ))

    def test_clinician_notes_and_questions_stay_on_mama_plus(self):
        amina = accounts.register("Amina", "amina.clinic@malezi.test", "welcome123", "Pregnancy", "")["user"]
        well.add_checkin(amina, "Tired", "A long afternoon.", date.today().isoformat())
        locked = well.list_clinicians(amina)
        self.assertTrue(locked)
        self.assertTrue(all(item["prep_locked"] and item["prep_note"] == "" for item in locked))
        self.assertTrue(all(item["credential_label"] == "Credentials not verified" for item in locked))
        self.assertNotIn("clinic card and two written questions", str(locked).lower())
        self.assertNotIn("long afternoon", str(locked).lower())
        featured = next(item for item in locked if item["name"] == "Wanjiru Adeya")
        self.assertTrue(featured["is_featured"])

        with self.assertRaises(HTTPException) as blocked_ask:
            well.ask_clinician(amina, featured["id"], "What should I carry to the visit?")
        self.assertEqual(blocked_ask.exception.status_code, 402)
        with self.assertRaises(HTTPException) as blocked_verify:
            well.verify_clinician(amina, featured["id"])
        self.assertEqual(blocked_verify.exception.status_code, 403)

        plus = accounts.subscribe(amina, "month")["user"]
        opened = well.list_clinicians(plus)
        note = next(item for item in opened if item["name"] == "Wanjiru Adeya")
        self.assertFalse(note["prep_locked"])
        self.assertIn("clinic card and two written questions", note["prep_note"].lower())
        question = well.ask_clinician(plus, note["id"], "What should I carry to the visit?")
        self.assertEqual(question["author_name"], "Amina")

        care = accounts.login("care@malezi.test", "village-care")["user"]
        verified = well.verify_clinician(care, note["id"])
        self.assertEqual(verified["credential_label"], "Verified expert")
        reply = well.reply_to_clinician(care, question["id"], "The card you were given, and water.")
        self.assertEqual(reply["author_name"], "Care Desk")
        placed = well.feature_clinician(plus, note["id"])
        self.assertEqual(placed["amount_kes"], 2500)


if __name__ == "__main__":
    unittest.main()
