import tempfile
import unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException

from app import database
from app.modules.accounts import service as accounts
from app.modules.circles import service as circles
from app.modules.mamawell import service as well
from app.modules.resource_exchange import service as resources


class AccountTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.sqlite3"
        self.path_patcher = patch.object(database, "DB_PATH", self.db_path)
        self.path_patcher.start()
        database.init_db()

    def tearDown(self):
        self.path_patcher.stop()
        self.temp_dir.cleanup()

    def test_register_login_and_gift_waiting_on_the_email(self):
        giver = accounts.register("Asha", "asha@malezi.test", "welcome123", "Pregnancy", "Due in August")
        gifted = accounts.gift_plus(giver["user"], "zawadi@malezi.test")
        self.assertIn("waiting", gifted["note"])

        joined = accounts.register("Zawadi", "zawadi@malezi.test", "welcome123", "Newborn", "")
        self.assertEqual(joined["user"]["plan"], "plus")

        signed_in = accounts.login("zawadi@malezi.test", "welcome123")
        self.assertEqual(signed_in["user"]["name"], "Zawadi")
        with self.assertRaises(HTTPException) as error:
            accounts.login("zawadi@malezi.test", "wrong-password")
        self.assertEqual(error.exception.status_code, 401)

    def test_a_new_mama_can_choose_plus_as_she_joins(self):
        joined = accounts.register("Asha", "asha.plus@malezi.test", "welcome123", "Pregnancy", "", "plus")
        self.assertEqual(joined["user"]["plan"], "plus")
        with database.connection() as db:
            payment = db.execute(
                "SELECT amount_kes, detail FROM payments WHERE user_id = ?",
                (joined["user"]["id"],)
            ).fetchone()
        self.assertEqual(payment["amount_kes"], 499)
        self.assertIn("Mama Plus", payment["detail"])

    def test_free_mama_cannot_open_a_third_circle_or_a_private_one(self):
        created = accounts.register("Amina", "amina-limit@malezi.test", "welcome123", "Pregnancy", "")
        user = created["user"]
        first = circles.create_circle("Amina", "Morning check-in", "Pregnancy", "A small morning circle.", "Welcome.", "public", user["id"])
        circles.create_circle("Amina", "Evening check-in", "Pregnancy", "A small evening circle.", "Welcome.", "public", user["id"])
        with self.assertRaises(HTTPException) as limited:
            circles.join_circle("new-mothers", "Amina", user["id"])
        self.assertEqual(limited.exception.status_code, 402)
        with self.assertRaises(HTTPException) as private:
            circles.create_circle("Amina", "Just us", "Pregnancy", "A private circle for sisters.", "Welcome.", "private", user["id"])
        self.assertEqual(private.exception.status_code, 402)
        self.assertTrue(any(item["id"] == first["id"] for item in circles.list_circles("Amina")))

    def test_plus_sees_a_new_item_while_the_village_waits(self):
        listing = resources.create_resource(
            "Njeri", "Soft hat", "Baby clothes", "New", "A tiny cotton hat.", "Kilimani"
        )
        hidden = resources.list_resources(access="village", viewer_name="Amina")
        preview = next(item for item in hidden if item["id"] == listing["id"])
        self.assertTrue(preview["preview_only"])
        self.assertEqual(preview["description"], "")
        self.assertGreaterEqual(preview["preview_hours"], 1)
        self.assertLessEqual(preview["preview_hours"], 12)

        open_listing = resources.list_resources(access="open", viewer_name="Amina")
        visible = next(item for item in open_listing if item["id"] == listing["id"])
        self.assertFalse(visible["preview_only"])
        self.assertEqual(visible["preview_hours"], 0)
        self.assertEqual(visible["description"], "A tiny cotton hat.")

    def test_journal_and_saving_stay_on_mama_plus(self):
        free = accounts.register("Halima", "halima@malezi.test", "welcome123", "Toddler", "")["user"]
        with self.assertRaises(HTTPException) as blocked:
            accounts.add_journal(free, "First step", "She let go of the sofa.", "2026-12-01")
        self.assertEqual(blocked.exception.status_code, 402)

        plus = accounts.subscribe(free, "month")["user"]
        entry = accounts.add_journal(plus, "First step", "She let go of the sofa.", "2026-12-01")
        self.assertEqual(accounts.list_journal(plus)[0]["id"], entry["id"])

        listing = resources.create_resource(
            "Mercy", "Sun hat", "Baby clothes", "Gently used", "A cotton hat with a brim.", "Westlands"
        )
        saved = resources.save_resource(plus, listing["id"], True)
        self.assertTrue(saved["saved"])
        self.assertEqual(resources.list_saved(plus)[0]["title"], "Sun hat")

    def test_a_reply_or_an_accepted_gift_leaves_a_notice(self):
        asha = accounts.register("Asha", "asha.notice@malezi.test", "welcome123", "Pregnancy", "")["user"]
        zawadi = accounts.register("Zawadi", "zawadi.notice@malezi.test", "welcome123", "Newborn", "")["user"]
        well.add_checkin(asha, "Tired", "A long afternoon.", date.today().isoformat())
        care = accounts.login("care@malezi.test", "village-care")["user"]
        session = well.list_sessions()[0]
        question = well.ask_question(asha, session["id"], "What should I ask if the visit feels rushed?")
        well.reply_to_question(care, question["id"], "Write two questions down before you go in.")
        notices = accounts.list_notices(asha)
        host_notes = [item for item in notices if item["kind"] == "host_reply"]
        self.assertEqual(len(host_notes), 1)
        self.assertEqual(host_notes[0]["target_page"], "well")
        self.assertEqual(host_notes[0]["target_tab"], "ask")
        self.assertIsNone(host_notes[0]["read_at"])
        self.assertNotIn("long afternoon", str(notices).lower())
        self.assertEqual(accounts.list_notices(care), [])

        plus = accounts.subscribe(zawadi, "month")["user"]
        clinician = next(item for item in well.list_clinicians(plus) if item["name"] == "Dr. Leah Kamau")
        asked = well.ask_clinician(plus, clinician["id"], "What should I write down after a fussy evening?")
        well.reply_to_clinician(
            care,
            asked["id"],
            "Write the feeds and how long it has lasted. This is a reminder, not a diagnosis."
        )
        clinician_notes = [item for item in accounts.list_notices(plus) if item["kind"] == "clinician_reply"]
        self.assertEqual(len(clinician_notes), 1)
        self.assertEqual(clinician_notes[0]["target_tab"], "experts")
        self.assertNotIn("long afternoon", str(accounts.list_notices(plus)).lower())
        self.assertEqual(accounts.list_notices(care), [])

        listing = resources.create_resource(
            "Zawadi", "Soft hat", "Baby clothes", "New", "A tiny cotton hat.", "Kilimani"
        )
        settled = (datetime.now(timezone.utc) - timedelta(days=2)).isoformat(timespec="seconds")
        with database.connection() as db:
            db.execute("UPDATE resources SET created_at = ? WHERE id = ?", (settled, listing["id"]))
        request = resources.create_request(listing["id"], "Asha", "I can collect this week.", asha["id"])
        resources.update_request_status(request["id"], "Zawadi", "accepted")
        accepted = [item for item in accounts.list_notices(asha) if item["kind"] == "request_accepted"]
        self.assertEqual(len(accepted), 1)
        self.assertEqual(accepted[0]["target_page"], "share")
        self.assertEqual(accepted[0]["target_tab"], "requests")
        self.assertIn("Soft hat", accepted[0]["body"])
        self.assertFalse(any(item["kind"] == "request_accepted" for item in accounts.list_notices(plus)))

        read = accounts.mark_notice_read(asha, accepted[0]["id"])
        self.assertIsNotNone(read["read_at"])
        with self.assertRaises(HTTPException) as missing:
            accounts.mark_notice_read(plus, accepted[0]["id"])
        self.assertEqual(missing.exception.status_code, 404)

    def test_today_lists_a_gathering_outside_the_open_circle(self):
        amina = accounts.register("Amina Meet", "amina.meet@malezi.test", "welcome123", "Pregnancy", "")["user"]
        circles.join_circle("expecting-mothers", "Amina Meet", amina["id"])
        soon = datetime.now(timezone.utc) + timedelta(days=2)
        later = datetime.now(timezone.utc) + timedelta(days=9)
        circles.create_event(
            "new-mothers",
            "Wanjiku",
            "A newborn afternoon",
            "Tea and a short check-in.",
            soon,
            "In person",
            "Junction mall, daytime"
        )
        circles.create_event(
            "expecting-mothers",
            "Amina Meet",
            "A later pregnancy check-in",
            "Bring a question.",
            later,
            "Online",
            "Online community room"
        )
        plus = accounts.subscribe(amina, "month")["user"]
        private = circles.create_circle(
            "Amina Meet", "Just us", "Pregnancy", "Sisters only.", "Welcome.", "private", plus["id"]
        )
        circles.create_event(
            private["id"],
            "Amina Meet",
            "A private sit-down",
            "Only this circle.",
            soon + timedelta(hours=3),
            "In person",
            "A home nearby"
        )
        njeri = accounts.register("Njeri Meet", "njeri.meet@malezi.test", "welcome123", "Newborn", "")["user"]
        home = accounts.home_for(njeri)
        names = [event["circle_name"] for event in home["upcoming_events"]]
        self.assertIn("New Mothers", names)
        self.assertNotIn("Just us", names)
        self.assertLessEqual(len(home["upcoming_events"]), 5)
        self.assertEqual(home["next_event"]["id"], home["upcoming_events"][0]["id"])
        self.assertEqual(home["next_event"]["title"], "A newborn afternoon")
        self.assertEqual(home["next_event"]["suggested"], 1)
        self.assertTrue(all(event["circle_id"] and event["circle_name"] for event in home["upcoming_events"]))
        own = accounts.home_for(plus)
        self.assertIn(private["id"], [event["circle_id"] for event in own["upcoming_events"]])

    def test_an_offer_a_gathering_and_a_circle_leave_a_notice_but_a_post_does_not(self):
        asha = accounts.register("Asha", "asha.village@malezi.test", "welcome123", "Pregnancy", "")["user"]
        zawadi = accounts.register("Zawadi", "zawadi.village@malezi.test", "welcome123", "Newborn", "")["user"]
        plus = accounts.subscribe(zawadi, "month")["user"]
        care = accounts.login("care@malezi.test", "village-care")["user"]

        listing = resources.create_resource(
            "Zawadi", "Cotton wrap", "Baby clothes", "Gently used", "A soft wrap.", "South B"
        )
        offered = [item for item in accounts.list_notices(asha) if item["kind"] == "item_offered"]
        self.assertEqual(len(offered), 1)
        self.assertEqual(offered[0]["target_page"], "share")
        self.assertEqual(offered[0]["target_tab"], "browse")
        self.assertIn("Cotton wrap", offered[0]["body"])
        self.assertNotIn("South B", offered[0]["body"])
        self.assertNotIn("soft wrap", offered[0]["body"].lower())
        self.assertFalse(any(item["kind"] == "item_offered" for item in accounts.list_notices(plus)))

        settled = (datetime.now(timezone.utc) - timedelta(days=2)).isoformat(timespec="seconds")
        with database.connection() as db:
            db.execute("UPDATE resources SET created_at = ? WHERE id = ?", (settled, listing["id"]))
        first = resources.create_request(listing["id"], "Asha", "I can meet this week.", asha["id"])
        received = [item for item in accounts.list_notices(plus) if item["kind"] == "request_received"]
        self.assertEqual(len(received), 1)
        self.assertEqual(received[0]["target_tab"], "requests")
        self.assertIn("accept or decline", received[0]["body"])
        self.assertFalse(any(item["kind"] == "request_received" for item in accounts.list_notices(asha)))

        resources.update_request_status(first["id"], "Asha", "cancelled")
        withdrawn = [item for item in accounts.list_notices(plus) if item["kind"] == "request_withdrawn"]
        self.assertEqual(len(withdrawn), 1)
        self.assertIn("Cotton wrap", withdrawn[0]["body"])
        self.assertFalse(any(item["kind"] == "request_withdrawn" for item in accounts.list_notices(asha)))

        second = resources.create_request(listing["id"], "Asha", "I can still collect it.", asha["id"])
        resources.update_request_status(second["id"], "Zawadi", "rejected")
        declined = [item for item in accounts.list_notices(asha) if item["kind"] == "request_declined"]
        self.assertEqual(len(declined), 1)
        self.assertIn("will not come to you", declined[0]["body"])
        self.assertFalse(any(item["kind"] == "request_declined" for item in accounts.list_notices(plus)))
        care_kinds = {item["kind"] for item in accounts.list_notices(care)}
        self.assertTrue(care_kinds.isdisjoint({"request_received", "request_withdrawn", "request_declined", "request_accepted"}))

        soon = datetime.now(timezone.utc) + timedelta(days=3)
        event = circles.create_event(
            "expecting-mothers",
            "Zawadi",
            "A quiet afternoon",
            "Tea and a short check-in.",
            soon,
            "In person",
            "Junction mall, daytime"
        )
        gatherings = [item for item in accounts.list_notices(asha) if item["kind"] == "gathering"]
        self.assertEqual(len(gatherings), 1)
        self.assertEqual(gatherings[0]["target_page"], "circles")
        self.assertEqual(gatherings[0]["target_tab"], "events")
        self.assertEqual(gatherings[0]["target_id"], "expecting-mothers")
        self.assertFalse(any(item["kind"] == "gathering" for item in accounts.list_notices(plus)))

        circles.rsvp_to_event(event["id"], "Asha")
        circles.rsvp_to_event(event["id"], "Asha")
        coming = [item for item in accounts.list_notices(plus) if item["kind"] == "rsvp"]
        self.assertEqual(len(coming), 1)
        self.assertEqual(coming[0]["target_id"], "expecting-mothers")
        self.assertIn("A quiet afternoon", coming[0]["body"])
        self.assertFalse(any(item["kind"] == "rsvp" for item in accounts.list_notices(asha)))

        opened = circles.create_circle(
            "Asha", "Afternoon rest", "Pregnancy", "A small public circle.", "Welcome.", "public", asha["id"]
        )
        circle_notes = [item for item in accounts.list_notices(plus) if item["kind"] == "circle_opened"]
        self.assertEqual(len(circle_notes), 1)
        self.assertEqual(circle_notes[0]["target_tab"], "communities")
        self.assertEqual(circle_notes[0]["target_id"], opened["id"])
        self.assertFalse(any(item["kind"] == "circle_opened" for item in accounts.list_notices(asha)))

        private = circles.create_circle(
            "Zawadi", "Just us two", "Newborn", "A private circle.", "Welcome.", "private", plus["id"]
        )
        self.assertFalse(any(
            item["kind"] == "circle_opened" and item["target_id"] == private["id"]
            for item in accounts.list_notices(asha)
        ))

        before = len(accounts.list_notices(asha)) + len(accounts.list_notices(plus)) + len(accounts.list_notices(care))
        circles.join_circle("expecting-mothers", "Asha", asha["id"])
        post = circles.create_post(
            "expecting-mothers", "Asha", "A quiet note", "Nothing for the bell.", "story", asha["id"]
        )
        circles.add_comment(post["id"], "Zawadi", "Glad you are here.")
        after = len(accounts.list_notices(asha)) + len(accounts.list_notices(plus)) + len(accounts.list_notices(care))
        self.assertEqual(before, after)
        kinds = {item["kind"] for item in accounts.list_notices(asha) + accounts.list_notices(plus) + accounts.list_notices(care)}
        self.assertNotIn("post", kinds)


if __name__ == "__main__":
    unittest.main()
